# このテンプレートでS2S Deviceを開発する

このファイルは、競技リポジトリ全体で端末を実装・レビューするAIへの指示です。利用者が「誰の、何を観測して、どこで見たいか」を説明したら、動くPublisher、対応するS4S Profile、再現可能な試験、設置担当が使える手順までを一つの変更にします。共用実装で要件を満たす場合は、その実装を選んで競技側の設定と試験を作ります。

## 1. 依頼を実装に落とす

- 最初に `git status --short --branch`、[sport.json](sport.json)、対象のProfile、[既存の端末設定](s2s/publishers)、[試験対象](tests/scenarios.json)を読む。テンプレートから生成したリポジトリでは、利用者の既存の実装と変更を引き継ぐ。
- 観測対象（選手・艇・機材など）、観測項目・単位・周期、対象機種・ファームウェア・センサー接続、許容する通信断と欠測、閲覧先を依頼から整理する。配線・計測レンジなど、実装を左右する不明点だけ質問する。機材が手元にない間は固定入力で取得・変換・送信待ち・再送を動かす。
- 自身の競技の実装先は現在の `sport.json` が公開するProfileから決める。以下のtestbenchへのリンクはテンプレートの固定例である。たとえば「選手の位置と3軸加速度を5秒ごと」なら、まず [tracker/v1の契約](https://github.com/nii-ccrd/sinetstream-s2s-sport-template/blob/7de1e2e555d51034406fe535a4646bcb34926544/s4s/tracker/v1/README.md) と [module.json](https://github.com/nii-ccrd/sinetstream-s2s-sport-template/blob/7de1e2e555d51034406fe535a4646bcb34926544/s2s/publishers/tracker/v1/module.json) を照合する。対応機種で観測契約も同じなら共用実装の取得間隔を使う。異なる単位、6軸生値、カメラ映像が必要なら対応する別のProfileを選ぶか定義する。

## 2. 変更先を選ぶ

| 競技リポジトリの場所 | 役割・更新するもの |
| --- | --- |
| `sport.json`、`s4s/sport.json` | 前者はSport ID、競技Release、採用候補のProfile・Publisher・Subscriber・設定、SDKの版とSHA-256。後者はSportの表示名・順序。 |
| `s4s/<entity-type>/<entity-version>/` | `profile.json`、メッセージ種別ごとの `<type>.schema.json`、項目・単位を説明するREADME、`examples/*.json` と `examples/invalid/*.json`。例は `{"topic": …, "payload": […]}` の形。 |
| `s2s/publishers/<entity-type>/<entity-version>/` | 端末の配布定義 `module.json`。直接実装する端末は同じディレクトリに配布対象コード・試験入力・確定した配布ファイルを置く。 |
| `s2s/subscribers/<subscriber-id>/<series>/` | 閲覧側が受け取るProfileとメッセージ種別。既存Viewerを使う場合は、その期待する項目・単位・欠損の扱いを照合する。 |
| `tests/`、`docs/s4s/index.md`、`docs/s2s/index.md` | 端末の模擬入力・自動試験・再現手順、無線で送る契約、設置・登録・閲覧手順。 |
| `S4S_COMMIT`、`TOOLKIT_COMMIT`、`verify.sh`、`public-tools/` | テンプレートの参照版と検証入口。`verify.sh` は `TOOLKIT_COMMIT` の検証スクリプトを使い、その基盤が固定したS4Sを取得する。版を変えるときは両者の固定値と試験結果を照合する。 |

新しい競技では `sport.json` の `profiles` に完全な `<sport>/<entity-type>/<entity-version>` を、`publishers` に `<entity-type>/<entity-version>` を登録する。Profileのディレクトリ、schemaの `$id`、入力例のtopic、Publisherの `profile`、Subscriberの `inputs`、`tests/scenarios.json`、両方の競技文書を同じ契約にそろえる。使う構成だけを競技Releaseに含める。共通の観測項目群や検証規則に追加が必要なら、固定版S4Sへの変更と採用順をPRに記す。[S4Sへの提案](https://s4s.tmu.ac/propose.html) · [S2Sへの採用](https://s2s.tmu.ac/sport-packages.html)

### 共用実装を使う

`module_ref.module_id` と `module_ref.series` は採用先S2Sに存在する実装を指す。サンプルの `tracker/v1` は `atoms3r-tracker/v1`、`tracker/v2` は `atoms3r-motion/v1` を使う。選択したProfileは端末登録と設定に保持する。同じ実装を別の競技で使うときも、取得時のTopicはその競技のProfileから組み立てる。SportのRelease、S4SのEntity Version、端末のModule Series・Module Releaseは個別に扱う。

### 独自のPublisher Moduleを作る

1. 配布する実装を `s2s/publishers/<entity-type>/<entity-version>/firmware/` に作る。競技側の `module.json` に `manifest_version: 1`、`profile` と実装の `module_id`、`series`、`release`、`title`、`summary`、`sensors`、`targets` を持たせる。各targetに `id, board, runtime, firmware, method, files` を明記する。固定版のWeb Serialは `raw-repl` 方式。異なるボード・ランタイムを使う場合は、登録・資格情報の受け渡し・更新方法をその機種用に決め、対応が必要な基盤側の変更も示す。[Publisher Catalogの仕様](https://s2s.tmu.ac/registration.html#publisher-catalog)
2. センサー読み取り、物理単位への変換、SenML組立、永続キュー、通信を個別に試せるようにする。模擬入力も実機と同じ変換・送信処理を通す。S4Sの例はトピック付きだが、Moduleの `samples` が読む `examples/` のファイルはSenML配列。BLEを使う場合は `ble.version` と `ble.fields` を設定し、各フィールドに型・単位・範囲・既定値を宣言し、端末でも検証して保存値を読み戻す。対応する配布ファイル `module_settings.py` は定義から生成される。
3. 対応機種では導入時に渡された `s2s_identity.json` と `s2s_config.json` を読み込み、配布対象の全ファイルを `targets[].files` に載せる。AtomS3Rでは固定版の `firmware/main.py` が起動スロットを選び、`tracker.run(confirmed)` を呼ぶ。センサーのドライバーを差し替えるときも入口と更新・復旧手順を保つ。[参照実装（固定版・基盤へのアクセスが必要）](https://github.com/nii-ccrd/sinetstream-s2s/tree/6f3ba22d468c7f3ee0b48e3f3271d3fd57f852f4/publisher/_/atoms3r-tracker/v1)
4. 新しいModule Releaseで配布内容を確定する。固定版S2Sの `scripts/seal-publisher.mjs` に競技側の実装ディレクトリを渡し、生成した `targets[].sha256` と `archive/` の原本をコミットする。既に配布した版・ハッシュは維持する。採用時に競技側の実装一式がS2Sの `publisher/<sport>/<entity-type>/<entity-version>/` に配置される。複数競技で共用する新実装は、S2S基盤の `publisher/_/<module-id>/<series>/` に提案する。

### カメラ端末を作る場合

[Camera Segmentの例](https://github.com/nii-ccrd/sinetstream-s2s-sport-template/blob/7de1e2e555d51034406fe535a4646bcb34926544/s4s/camera-segment/v1/README.md)を読み、Linuxの標準撮影入力ならMedia SDKの `capture`・`upload`・`status` を使う。独自の撮影入力なら、確定したH.264/fMP4区間を `MediaWriter.submit_segment` に渡す。録画UUID、区間連番、取得開始UTC、長さ、フレーム数、投影法、時計の種類と誤差を保持する。SDKが署名付きHTTPSで原本を送り、Device WSSで通知し、S2Sの保存状態を照合する。取得と再送を並行できるローカルスプールを確保し、固定映像で再送後の区間数・再生を確認する。[映像の取り込みとClip](https://s2s.tmu.ac/video.html) · [Media SDK（固定版・基盤へのアクセスが必要）](https://github.com/nii-ccrd/sinetstream-s2s/tree/6f3ba22d468c7f3ee0b48e3f3271d3fd57f852f4/packages/media-python)

## 3. センサー端末の送信契約

- **宛先と識別子**　Topicは `s4s/v1/<sport>/<entity-type>/<entity-version>/<device-id>/<entity-id>/<message-type>`。Device IDは導入時に登録した端末の永続UUID、Entity IDは選手や艇などの観測対象。Area・Session・Teamへの配送はS2Sが判定する。[トピックとID](https://s4s.tmu.ac/topics.html)
- **取得時刻と値**　送信するJSONはSenML配列。UTCのUnix秒を使い、`bt + t` が実際の取得時刻になるようにする。起動ごとに `meta/boot_id` を生成し、同じ起動内では各サンプルに一意な `meta/seq` を付ける。時刻未確定時の扱いを決め、欠測を数える。軸・符号・スケール・単位、バッチ上限は選んだProfileに合わせる。たとえば `tracker/v1` の未測位は `gps/fix=0` と3軸加速度で表し、緯度・経度を省略する。[観測とSenML](https://s4s.tmu.ac/data.html)
- **通信と認可**　登録先が配布した接続方式・ホスト・ポート・CA・Device資格情報を使う。Device WSSはMQTT 3.1.1の `/mqtt/device`、直接MQTT/TLSはインスタンスが指定した接続先。サーバー証明書とホスト名を検証し、QoS 1、retainなしで許可されたProfileと自身のUUIDにpublishする。MicroPythonのWSS実装は `sport.json` に固定した `umqtt-wss` を利用できる。[クライアントの使い方（固定版・基盤へのアクセスが必要）](https://github.com/nii-ccrd/sinetstream-s2s/tree/6f3ba22d468c7f3ee0b48e3f3271d3fd57f852f4/packages/umqtt-wss)
- **秘密情報**　Wi-Fiのパスワード、Device資格情報、署名付きURLはローカル設定に限定し、コード・ログ・試験入力・Releaseに含めない。[S2Sの認可](https://s2s.tmu.ac/access.html)
- **切断、再起動、更新**　取得時点のTopic・payloadを対で保存する。再送では時刻、Entity ID、`(device-id, boot_id, seq)` と値を引き継ぐ。S2Sの観測取り込み経路はDB保存または同一観測の確認後にPUBACKを返す。確認が返るまでキューに残し、応答喪失時は同じ観測を再送する。書き込み途中・容量上限を扱い、未確認データの保護と欠測件数を試す。取得周期を保証する場合は再接続や保存確認待ちの間も取得を進める。互換更新でUUID・資格情報・設定・未送信キューを引き継ぐ。[受信と保存](https://s2s.tmu.ac/data.html) · [端末の更新](https://s2s.tmu.ac/registration.html#device-update)

### 実装例　取得した1件を送信待ちに渡す

次は `tracker/v1` と同じ契約に対する変換関数です。呼び出し側が取得時のProfile・識別子・UTCと、すでに `m/s2` に換算した本体軸の加速度を渡します。戻り値の組をそのままキューに保存すれば、無線やセンサーをつながずに出力を[測位あり](https://github.com/nii-ccrd/sinetstream-s2s-sport-template/blob/7de1e2e555d51034406fe535a4646bcb34926544/s4s/tracker/v1/examples/tracker-fix.json)・[未測位](https://github.com/nii-ccrd/sinetstream-s2s-sport-template/blob/7de1e2e555d51034406fe535a4646bcb34926544/s4s/tracker/v1/examples/tracker-no-fix.json)の固定入力と照合できます。

```python
def tracker_sample(profile, device_id, entity_id, boot_id, seq, utc_s, accel_ms2, position):
    topic = "s4s/v1/%s/%s/%s/periodic" % (profile, device_id, entity_id)
    records = [
        {"bt": utc_s, "n": "meta/boot_id", "vs": boot_id},
        {"n": "meta/seq", "u": "count", "v": seq},
        {"n": "gps/fix", "v": int(position is not None)},
    ]
    if position is not None:
        lat, lon = position
        records.extend([{"n": "gps/lat", "u": "lat", "v": lat},
                        {"n": "gps/lon", "u": "lon", "v": lon}])
    ax, ay, az = accel_ms2
    for name, value in (("imu/ax", ax), ("imu/ay", ay), ("imu/az", az)):
        records.append({"n": name, "u": "m/s2", "v": value})
    return topic, records
```

### MicroPython Device SDKを使う場合

[全件・区間送信の例](examples/device-sdk/record.py) と [SDKの固定値](examples/device-sdk/sdk.lock.json) を参照する。録画用のMedia SDKとは独立している。SDKを変更する場合はS2S側で行い、Sport側は検出器、計測の開始・停止、送信の許可条件を持つ。Wi-Fi接続だけで計測を停止しない。全件をSDに記録し、送信時に区間を選ぶ。検出器なしでは全件を送信する。検出器を指定してイベントなしの場合は0件となる。判定による除外、FIFO欠測、キュー破棄を別々に確認する。SDKの更新時は固定コミットと3ファイルのハッシュを更新し、配布する場合は新しいModule Releaseに含める。SINETStream経路はv3を指定し、既存の生SenML JSON経路とは受信設定を分ける。

## 4. レビュー時に確かめること

各項目は「入力 → 期待結果」で判定し、結果を再現するコマンドか試験記録を添える。端末種別に該当する行を使う。

| 確認 | 合格を示す証拠 |
| --- | --- |
| 契約と読み取り | 既知のセンサー値から実際のコードが作ったTopicとSenMLがProfileに適合。軸・単位・取得時刻の期待値が一致し、未測位例は成功、不正な型・必須項目欠落は拒否。 |
| 切断・再送 | Wi-Fi断中に取得し、Entity IDを変更して再起動。保存直後の応答喪失も再現し、旧対象・元時刻・同一キーの観測が履歴に1件だけ残る。未送信数と欠測数を照合する。 |
| 登録・認可・閲覧 | 承認済みDeviceは送信可能。別UUIDへの送信と失効後の接続は拒否。共有SessionのLiveと履歴で同じObservation IDを確認し、未共有Teamは取得できない。 |
| 配布・互換更新 | 対応機種・ファームで新しい版とSHA-256が一致。更新を中断しても復旧し、以前の設定・キューを読み出せる。 |
| 実機固有の動作 | 機種、ファーム版、配線、取得周期・試験時間・件数・欠測、センサー単位や時刻の基準を記録。カメラでは再生した原本の時刻範囲・フレーム数も照合。 |

[READMEの公開検査と隔離結合試験](README.md#4-変更を検証する)を使う。`tests/scenarios.json` は試験内容の宣言なので、独自の読み取り・再送については実行可能な端末テストを添える。PRには変更したProfile・Module・対象機種、実行コマンドと結果、依存する上流変更、実機確認済みの項目と未確認の条件を記す。[S2Sの受入確認](https://s2s.tmu.ac/verification.html) · [testbenchの実機試験記録](https://s2s.tmu.ac/testbench.html)

## Subscriberを作るとき

[固定入力と最小例](examples/subscriber/README.md)から始め、競技固有の演算は競技側、WSS・履歴・認可・動画・時間軸は利用先のSubscriber SDKへ置く。`dashboard.json` のAudience・対応入力・軸と単位を明示し、未測位や単位違いの例を表示してレビューする。観戦には公開済みの項目のみを使う。`view` のクエリや部品の非表示だけで認可しない。TeamやSessionを切り替えたら以前の購読と動画を破棄する。外部スクリプトや固定のS2Sホスト名に依存しない。
