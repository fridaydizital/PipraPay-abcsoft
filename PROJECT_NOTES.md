# PipraPay প্রকল্প নোট

মূল backend D:/it/PipraPay-abcsoft। Android source D:/it/PipraPay-V3-App।

১ ডিসেম্বর ২০২৬ — pp-functions.php-এ SMS evidence lock, TrxID lock ও database transaction দিয়ে personal payment approval, session completion এবং SMS consumption একসঙ্গে হয়। Webhook একই transaction-এ webhook_log-এ সংরক্ষিত হয়। index.php-এর বিদ্যমান cron pp_deliver_pending_webhooks চালায়। ব্যর্থ delivery retry হয়, নির্ধারিত attempt শেষ হলে canceled log পর্যালোচনা করতে হবে।

pp-adapter.php SMS সংরক্ষণ সফল হলে receipt দেয়। SMS-এর timestamp সংরক্ষণ করে। Personal gateway settings-এ sms_device_id ও sms_sim_slot যোগ হয়েছে। সঠিক paired device ও SIM 1/2 প্রতিটি personal gateway-তে সেট করতে হবে। Mapping না থাকলে স্বয়ংক্রিয় matching বন্ধ থাকে।

Android PipraPayApi ও SmsReceipts প্রতিটি SMS-এর acknowledgement যাচাই করে। PrefManager পাঠানোর আগে queue স্থায়ীভাবে সংরক্ষণ করে এবং শুধু স্বীকৃত ID সরায়। Worker/service/UI পুরো queue স্বয়ংক্রিয়ভাবে মুছে ফেলে না।

পরীক্ষা — isolated MariaDB sandbox-এ ৪২/৪২ approval ও webhook assertion, ১১২/১১২ API/security assertion। SMS parser → completed payment → mock merchant order Paid, HTTP 503 retry, duplicate SMS/webhook ও webhook storage failure rollback পরীক্ষা হয়েছে। Gradle assembleDebug এবং ৩/৩ SmsReceipts unit test পাস। APK signature verify পাস। APK PipraPay-V3-App/PipraPay-auto-approve-sandbox.apk, debug certificate দিয়ে signed।

Build — JDK 17 ও Android platform 34/build-tools 35 দিয়ে gradlew.bat :app:assembleDebug :app:testDebugUnitTest। এই কম্পিউটারে ANDROID_HOME বর্তমানে ব্যবহারকারীর Temp/pipra-android-sdk। SDK সরালে path আপডেট করতে হবে।

প্রকাশের আগে backend backup নিয়ে সংশ্লিষ্ট PHP ও gateway class পরিবর্তন আপলোড, device/SIM mapping সেট এবং বিদ্যমান সুরক্ষিত cron নিয়মিত চলা নিশ্চিত করতে হবে। APK production update-এর জন্য বিদ্যমান signing certificate প্রয়োজন। কোড GitHub-এ প্রকাশের জন্য প্রস্তুত। Live server-এ deploy হয়নি। বাস্তব ফোনে SMS receive/reconnect, বাস্তব merchant HTTP webhook এবং concurrent process stress পরীক্ষা বাকি। ADB-তে কোনো ফোন পাওয়া যায়নি। কোনো বাস্তব টাকা ব্যবহার হয়নি।

পরবর্তী PipraPay কাজ শেষে প্রাসঙ্গিক পরীক্ষা করে কোড commit ও GitHub-এ push করতে ব্যবহারকারীর স্থায়ী অনুমতি আছে। PROJECT_NOTES.md আলাদা commit হবে। Secret/config ও build cache stage করা যাবে না।

১ ডিসেম্বর ২০২৬ — billing.fridaydizital.com-এ ১৪টি backend PHP ফাইল প্রকাশ হয়েছে। মূল live path /home/fridaydizital.com/billing.fridaydizital.com। পূর্বের ফাইল backup /root/piprapay-backups/20261201-autoapprove/backend-before.tar.gz। পূর্বের source baseline মিলেছে, php -n -l-এ ১৪ ফাইল পাস, তিনটি মূল ফাইলের SHA256 লোকালের সঙ্গে মিলেছে, homepage HTTP 200। Default CLI php lint-এ signal 11 হয়েছে, -n lint সফল। Live DB-তে device, personal gateway ও webhook record শূন্য। বাস্তব auto approval চালাতে paired device এবং gateway/SIM mapping দরকার। Live payment চালানো হয়নি।
