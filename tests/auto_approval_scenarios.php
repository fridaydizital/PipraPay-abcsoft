<?php
// Included by the guarded sandbox suite before fixture cleanup.
$ref='TEST-WEBHOOK';
create_test_transaction($pdo,$db_prefix_str,$ref,'test-brand-1','65.00');
create_test_session($pdo,$db_prefix_str,$ref,'test-brand-1','test-gw-1','bkash','01799999999','65.00');
$pdo->prepare("UPDATE {$db_prefix_str}transaction SET webhook_url=? WHERE ref=?")->execute(['https://merchant.example.invalid/payment',$ref]);
$sms='You have received Tk 65.00 from 01799999999. Fee Tk 0.00. Balance Tk 165.00. TrxID TESTTRXWEB1 at 01/12/2026 15:00';
$parsed=MFSMessageVerified('bkash',$sms);
test_assert(is_array($parsed), 'E2E SMS parser accepts receiving message');
$id=create_test_sms($pdo,$db_prefix_str,$parsed['mfs'],$parsed['sender'],$parsed['amount'],$parsed['trxid']);
$pdo->exec("UPDATE {$db_prefix_str}sms_data SET simslot='2' WHERE id=$id");
$result=pp_process_personal_payment_sms($id);
test_assert(empty($result['matched']), 'Wrong receiving SIM cannot approve');
$pdo->exec("UPDATE {$db_prefix_str}sms_data SET simslot='1' WHERE id=$id");
$pdo->exec("CREATE TRIGGER sandbox_reject_webhook BEFORE INSERT ON {$db_prefix_str}webhook_log FOR EACH ROW SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='sandbox storage failure'");
try {
    $failed=pp_process_personal_payment_sms($id);
    test_assert(empty($failed['matched']), 'Webhook storage failure prevents approval');
    $q=$pdo->prepare("SELECT status FROM {$db_prefix_str}transaction WHERE ref=?");$q->execute([$ref]);
    test_assert($q->fetchColumn()==='initiated', 'Failed approval rolls payment back');
    test_assert($pdo->query("SELECT status FROM {$db_prefix_str}sms_data WHERE id=$id")->fetchColumn()==='approved', 'Rollback preserves SMS for retry');
} finally {
    $pdo->exec('DROP TRIGGER sandbox_reject_webhook');
}
$result=pp_process_personal_payment_sms($id);
test_assert(!empty($result['matched']), 'Mapped SMS completes payment');
$stmt=$pdo->prepare("SELECT * FROM {$db_prefix_str}webhook_log WHERE payload LIKE ?");
$stmt->execute(['%TEST-WEBHOOK%']);$event=$stmt->fetch();
test_assert($event && $event['status']==='pending', 'Paid payment has durable pending webhook');
$pdo->exec('CREATE TABLE IF NOT EXISTS sandbox_merchant_orders (ref varchar(64) PRIMARY KEY, status varchar(20), applications int NOT NULL DEFAULT 0)');
$pdo->prepare('REPLACE INTO sandbox_merchant_orders (ref,status) VALUES (?,?)')->execute([$ref,'pending']);
$GLOBALS['pp_test_webhook_transport']=function($jobs){return array_fill_keys(array_column($jobs,'id'),503);};
pp_deliver_pending_webhooks();
test_assert($pdo->query("SELECT status FROM {$db_prefix_str}webhook_log WHERE id=".$event['id'])->fetchColumn()==='pending','HTTP 503 keeps webhook for retry');
$GLOBALS['pp_test_webhook_transport']=function($jobs)use($pdo,$db_prefix_str){
 $codes=[];
 foreach($jobs as $job){
  $payload=$job['payload'];$ref=$payload['pp_id'];
  // Mock merchant independently verifies the stored payment before recording paid.
  $q=$pdo->prepare("SELECT status,amount,currency,trx_id FROM {$db_prefix_str}transaction WHERE ref=?");$q->execute([$ref]);$verified=$q->fetch();
  if(!$verified || $verified['status']!=='completed' || money_round($verified['amount'])!==$payload['amount'] || $verified['currency']!==$payload['currency'] || $verified['trx_id']!==$payload['transaction_id']){$codes[$job['id']]=422;continue;}
  $pdo->prepare("UPDATE sandbox_merchant_orders SET status='paid',applications=applications+1 WHERE ref=? AND status='pending'")->execute([$ref]);
  $codes[$job['id']]=200;
 }
 return $codes;
};
pp_deliver_pending_webhooks();
$order=$pdo->query("SELECT * FROM sandbox_merchant_orders WHERE ref='TEST-WEBHOOK'")->fetch();
test_assert($order['status']==='paid' && (int)$order['applications']===1,'Merchant verifies webhook and records order Paid once');
$pdo->exec("UPDATE {$db_prefix_str}webhook_log SET status='pending' WHERE id=".$event['id']);
pp_deliver_pending_webhooks();
test_assert((int)$pdo->query("SELECT applications FROM sandbox_merchant_orders WHERE ref='TEST-WEBHOOK'")->fetchColumn()===1,'Duplicate webhook does not apply payment twice');
$result=pp_process_personal_payment_sms($id);
test_assert(($result['code']??'')==='SMS_ALREADY_USED','Duplicate SMS is not consumed twice');
$pdo->prepare("DELETE FROM {$db_prefix_str}webhook_log WHERE id=?")->execute([$event['id']]);
unset($GLOBALS['pp_test_webhook_transport']);
