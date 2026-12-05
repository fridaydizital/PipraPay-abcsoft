# PipraPay প্রকল্প নোট

মূল backend: D:/it/PipraPay-abcsoft। Android: D:/it/PipraPay-V3-App। Live: /home/fridaydizital.com/billing.fridaydizital.com; URL https://billing.fridaydizital.com।

## গুরুত্বপূর্ণ ফাইল ও flow
pp-functions.php: SMS evidence/TrxID locking, database transaction, payment completion এবং webhook outbox। pp-adapter.php: SMS receipt acknowledgement। Personal gateway class: paired device/SIM mapping; mapping না থাকলে auto matching বন্ধ। index.php cron: pending webhook retry। Android PipraPayApi, SmsReceipts ও PrefManager: persist queue, কেবল acknowledged SMS ID সরানো।

## ৩ ডিসেম্বর ২০২৬ — GitHub automation
Backend .github/workflows/deploy.yml: main-এ code push → isolated deploy/recovery test → PHP lint → restricted SSH deploy → public deployed SHA যাচাই। শুধু Markdown/tests পরিবর্তনে deploy চলে না; Actions থেকে manual run করা যায়। deploy/server-deploy.py server-এ /usr/local/sbin/piprapay-deploy হিসেবে root-owned installed। /opt/piprapay-deploy/deployed authoritative revision; একই স্থানে backups ও deployment lock। Existing live file পুরোনো revision-এর সঙ্গে না মিললে overwrite বন্ধ; health failure-এ পরিবর্তিত ফাইল rollback। Config, media, database ও installer-এর আলাদা live edit অক্ষত। Server helper পরিবর্তন হলে reviewed script আলাদাভাবে আপডেট করতে হবে। Migration স্বয়ংক্রিয় চলে না।

Android .github/workflows/android.yml: main-এ app/build পরিবর্তন → unit tests → signed release APK → apksigner verification → GitHub Release ও SHA256SUMS। Version 3.1.<run number>, versionCode run number + 100। AppUpdater.java নিজের GitHub repo-র latest stable release চেক করে; MainActivity খোলায় update popup, Settings-এ manual check। নতুন APK Android installer দিয়ে ব্যবহারকারীর অনুমতিতে install হবে; নীরবে/background-এ install নয়। বর্তমান release v3.1.3।

Signing ও deploy credentials GitHub Actions Secrets-এ; local signing backup C:/Users/Ahmad/.codex/piprapay-signing, repository-র বাইরে। Secret values নোট/Git-এ রাখবেন না। প্রথম production certificate পুরোনো debug APK-এর সঙ্গে মেলে না; এমন APK-এর ওপর সরাসরি update সম্ভব নয়, uninstall করলে pairing/settings হারাতে পারে। ভবিষ্যৎ release একই signing key ব্যবহার করবে।

## পরীক্ষার প্রমাণ
Backend Actions run 47056604871 সফল: isolated temporary repository-তে deploy, live-edit conflict rejection ও failed-health rollback পরীক্ষা; PHP lint ও বাস্তব SSH deploy সফল। Public deployment-version.json-এ 42d1dbf07321307f9d60b0238d32ff555d12aba7 মিলেছে। Live installer SHA256 অপরিবর্তিত। এই task-এ business PHP পরিবর্তন হয়নি; live deploy revision marker যাচাই হয়েছে।
Android Actions run 47056510435 সফল: testDebugUnitTest, assembleRelease ও APK signature check। Version comparison test পুরোনো/সমান/নতুন/invalid version যাচাই করে। প্রকাশিত v3.1.2 APK download hash 455c3e0cbac04fdc2b11388036b73de25edbc43439d9d115eab4657adc5ea52a release checksum-এর সঙ্গে মিলেছে।
আগের sandbox: ৪২ approval/webhook assertion, ১১২ API/security assertion ও ৩ SMS receipt unit test পাস হয়েছিল; এই task-এ payment tests পুনরায় চালানো হয়নি। বাস্তব টাকা বা customer SMS ব্যবহার হয়নি।

## বাকি যাচাই ও পদ্ধতি
বর্তমানে C:/adb/adb.exe devices খালি; Windows-এ Android USB device দেখা যায়নি। তাই ফোনে update popup/download/install যাচাই বাকি। Local Temp SDK আগের path-এ এখন নেই; GitHub runner SDK দিয়ে build সফল। Production auto approval-এ paired device, gateway/SIM mapping ও সুরক্ষিত cron schedule নিশ্চিত করতে হবে; এগুলো CI setup-এর অংশ হিসেবে পরিবর্তন হয়নি। বাস্তব merchant webhook ও concurrent payment stress test বাকি।
পরবর্তী পরিবর্তন: নোট পড়ে কোড যাচাই → test → code commit/push → Actions ফল ও live revision যাচাই। PROJECT_NOTES.md আলাদা commit। .env, pp-config.php, local.properties, signing material বা build cache stage করবেন না। ব্যবহারকারী প্রাসঙ্গিক code commit/push করার স্থায়ী অনুমতি দিয়েছেন।

৩ ডিসেম্বর ২০২৬ — Android repository GitHub fork network থেকে standalone হয়েছে (API fork=false), default main ও পুরোনো commit/tag অক্ষত। v3.1.1/v3.1.2 releases, signing secrets ও active workflow বজায় আছে। Detach-এর পর manual workflow run 47061870130 সফল: unit tests, signed release build, apksigner check ও v3.1.3 publication। নতুন APK download checksum মিলেছে; পুরোনো v3.1.2 download-ও আগের checksum-এর সঙ্গে মিলে। main push trigger configuration অক্ষত; এই পরীক্ষায় workflow_dispatch ব্যবহার হয়েছে। ফোনে ইনস্টল পরীক্ষা এই ধাপে করা হয়নি।

## ৩ ডিসেম্বর ২০২৬ — SMS monitor পরিবর্তন
Server commit a3c8324 লাইভ। pp-content/pp-admin/pp-root/sms-data.php: dynamic Available/Used/Awaiting review/Error cards, status filter, SMS preview ও পুরো message। pp-content/pp-include/pp-adapter.php: summary counts, message/reason এবং authenticated device API-তে পৃথক review records; payment verification বদলানো হয়নি। Used মানে consumed record, নিশ্চিত paid দাবি নয়।
Android work/sms-monitor-ui branch-এর 137721f commit: SMS monitor header/counts, Sync now/Scan inbox, phone/server tabs, message cards ও server error state। SmsLogsFragment.java data loading ও queue sync; SmsLogAdapter.java card display; SmsLogEntry.java structured amount/TrxID; fragment_sms_logs.xml/item_sms_log.xml UI। ব্যবহারকারীর নির্দেশে main-এ merge, APK build বা release করা হয়নি; পরের corrections শেষে একসঙ্গে করতে হবে।
যাচাই: backend Actions 47089210633 সফল, PHP lint/deploy checks পাস; live deployment-version.json commit a3c8324022708bd64af9cbe9fdc3bfc3c85303ad নিশ্চিত। Android XML parse ও git diff check পাস; compile/device test করা হয়নি। Browser debugger সংযোগ সমস্যায় authenticated live page-এর visual/filter/copy পরীক্ষা অসম্পূর্ণ। বাস্তব SMS বা payment চালানো হয়নি। পরের ধাপে browser UI এবং Android compile/device/sync পরীক্ষা আবশ্যক।


৫ ডিসেম্বর ২০২৬ — SMS Log: আগের table-only scroll যথেষ্ট ছিল না। sms-data.php-তে ১১ কলামের পরিবর্তে labelled wrapping record cards (desktop চার, ছোট screen দুই কলাম), full-width message ও বিদ্যমান selection/actions রাখা হয়েছে। .page width সীমাবদ্ধ; payment/API logic অপরিবর্তিত। Commit 3f25147 live; Actions 47480803081 lint/deploy সফল, public SHA মিলেছে। Browser/device visual পরীক্ষা করা হয়নি; পরবর্তী যাচাইয়ে page overflow ও dropdown ব্যবহার পরীক্ষা করতে হবে। APK build/release হয়নি।

৫ ডিসেম্বর — horizontal blank space-এর প্রকৃত কারণ browser DOM measurement-এ শনাক্ত: 48টি pagination button nowrap থাকায় viewport 1600px হলেও document 2139px। sms-data.php-তে pagination flex-wrap ও parent min/max-width ঠিক করা হয়েছে। Commit 8c2742f live; Actions 47481331251 সফল এবং deployment marker মিলেছে। Fix-এর পরে browser measurement করা হয়নি। ব্যবহারকারীর সর্বশেষ নির্দেশ: শুধু Terminal দিয়ে কাজ করতে হবে, browser/computer UI control ব্যবহার করা যাবে না।
