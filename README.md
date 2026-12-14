# S2S Device 開発用 Sport テンプレート

観測したい対象と使いたいセンサーから、競技用の端末を作るためのテンプレートです。初期状態では、GPSと3軸加速度を送るAtomS3Rを例に、端末が送るデータ、S2Sから配布するプログラム、コーチが見る画面の関係をたどれます。

<p>
  <a href="https://s2s.tmu.ac/"><img src="assets/logos/s2s.png" width="80" height="60" alt="S2S 公式サイト"></a>
  <a href="https://s4s.tmu.ac/"><img src="assets/logos/s4s.png" width="80" height="60" alt="S4S 公式サイト"></a>
</p>

[S2S](https://s2s.tmu.ac/) は端末登録、Observationの収集・配信、Teamへの共有を担当します。[S4S](https://s4s.tmu.ac/) は端末と受信側が共有するMQTTトピック、観測項目、単位、メッセージ形式を定めます。

## Getting Started

### 1. 自分の競技リポジトリを作る

GitHubでこのテンプレートの **Use this template → Create a new repository** を選びます。作成したリポジトリの **Code** からURLをコピーし、次の `<URL>` を置き換えてください。

```sh
git clone <URL> my-sport
cd my-sport
git switch -c add/first-device
```

### 2. 正常な観測を1件調べる

最初の動作確認はPCのブラウザでできます。以下は公式テンプレートの固定版にあるtestbenchの例です。[測位ありの入力](https://github.com/nii-ccrd/sinetstream-s2s-sport-template/blob/7de1e2e555d51034406fe535a4646bcb34926544/s4s/tracker/v1/examples/tracker-fix.json)を開き、[S4Sのサンプル検証](https://s4s.tmu.ac/validator.html)に `topic` の値を「MQTTトピック」、`payload` の配列だけを「SenML JSON」として貼り、「検証する」を押します。「検証成功」と表示され、1サンプル、Entity ID `test-01` を確認できます。次に[未測位の例](https://github.com/nii-ccrd/sinetstream-s2s-sport-template/blob/7de1e2e555d51034406fe535a4646bcb34926544/s4s/tracker/v1/examples/tracker-no-fix.json)は成功し、[未測位なのに座標を含む例](https://github.com/nii-ccrd/sinetstream-s2s-sport-template/blob/7de1e2e555d51034406fe535a4646bcb34926544/s4s/tracker/v1/examples/invalid/no-fix-with-position.json)は拒否されることを確かめます。

この操作はブラウザ内の検証です。実装時は登録したDevice UUIDと現場のEntity IDでトピックを作り、同じ形式の配列を送ります。新設したProfileは公開前に手順4の固定版環境で検証します。

### 3. AIと端末を作る

cloneしたディレクトリをコーディングAIで開きます。[AGENTS.md](AGENTS.md) に、変更先、実装例、検証方法、レビューの判定条件があります。例えば次のように依頼できます。

> マラソン練習で、コーチが選手の位置と3軸加速度を5秒ごとに見たい。AtomS3R、UIFlow2 2.5.5、GPS Unit v1.1を使う。未測位でも加速度を記録し、Wi-Fiが切れた間のデータを後で送ってほしい。AGENTS.mdを読んで、既存実装を使える部分を確認し、必要なコード・設定と固定入力の試験まで作って。実機で確かめる項目も教えて。

独自の読み取り部が必要なら、「I²Cの気圧センサーで気圧も測りたい。型番は手元の部品表にある。既知の気圧を与えて単位と変換をテストし、配布する端末コードまで作って」のように、追加したい観測と使える機材を伝えてください。

| 作りたいもの | テンプレートの実例 | 実装の進め方 |
| --- | --- | --- |
| 既存のGPS・加速度トラッカーを競技に導入 | [Publisherの対応付け](https://github.com/nii-ccrd/sinetstream-s2s-sport-template/blob/7de1e2e555d51034406fe535a4646bcb34926544/s2s/publishers/tracker/v1/module.json) | Profileと項目・単位が合えば共用実装を参照する。 |
| 新しいセンサーを載せた端末 | [観測項目と固定入力](https://github.com/nii-ccrd/sinetstream-s2s-sport-template/blob/7de1e2e555d51034406fe535a4646bcb34926544/s4s/tracker/v1/README.md) | 自分のProfileを決め、センサーの読み取り、変換、送信待ちキューを実装する。配布先はAGENTS.mdの「独自のPublisher Module」に従う。 |
| 映像を送るカメラ端末 | [Camera Segmentの定義](https://github.com/nii-ccrd/sinetstream-s2s-sport-template/blob/7de1e2e555d51034406fe535a4646bcb34926544/s4s/camera-segment/v1/README.md) | Media SDKの撮影入力・時刻・保存先を設定し、固定映像でアップロードと再生を試す。 |

#### MicroPythonで全件送信と区間送信を試す

[Device SDKの固定版](examples/device-sdk/sdk.lock.json) と [実行例](examples/device-sdk/record.py) を使います。SDKはS2Sが管理し、Sport側にイベントの検知条件を書きます。この開発版は該当コミットを含むS2Sのチェックアウトが必要です。公開テンプレート単独で行う検査は次節を参照してください。

```sh
ref=$(python3 -c 'import json; print(json.load(open("examples/device-sdk/sdk.lock.json"))["commit"])')
tmp=$(mktemp -d)
git -C ../sinetstream-s2s worktree add --detach "$tmp/source" "$ref"
python3 "$tmp/source/scripts/build-device-sdk.py" "$tmp/kit"
python3 -B examples/device-sdk/record.py "$tmp/kit"
git -C ../sinetstream-s2s worktree remove "$tmp/source"
```

SDKのSHA-256を確認し、100件の6軸模擬入力を処理します。どちらの例も100件すべてを一時ディレクトリに記録します。既定では100件を送信します。踏切を連番30、着地を50と仮定して前後100 msを含める例では、連番20〜60の41件を送信し、59件を区間外として除外します。選択した観測の保存確認が済んだファイルを削除します。キューの破棄はどちらも0件です。送信先は模擬クライアントです。実際のジャンプ検知、SDのマウント、MQTTへの接続はSportの機材・構成に合わせます。通常の3軸版のProfileや既存配布物は変更しません。

### 4. 変更を検証する

**公開テンプレートだけでできる検査**には、Git、Python 3、Linuxの `sha256sum` を使います。パッケージの入力はコミット済みのファイルです。変更を試すときは、対象の差分を確認して作業ブランチにコミットしてから、リポジトリのルートで実行します。

```sh
repo=$(git remote get-url origin | sed -E 's#.*github.com[:/]##;s#\.git$##')
version=$(git show HEAD:sport.json | python3 -c 'import json,sys; print(json.load(sys.stdin)["version"])')
out=$(mktemp -d)
PYTHONDONTWRITEBYTECODE=1 python3 public-tools/competition.py . "$repo" "$version" "$out/sport.zip" > "$out/SHA256SUMS"
(cd "$out" && sha256sum -c SHA256SUMS)
```

`sport.zip: OK` が目印です。この検査は宣言されたProfile、メッセージ種別に合う入力例、Publisher・Subscriberの対応付け、ZIPの再現性を調べます。センサーのドライバーを変更したときは、そのコードを模擬入力で動かした結果も一緒に記録してください。

**模擬端末からS2Sの保存・閲覧まで試す**には、S2S・S4S基盤リポジトリをcloneできるLinux環境で、Git、Python 3、Node.js 24とnpm、OpenSSL、Docker EngineとComposeを用意します。テンプレートのルートから実行してください。

```sh
sh verify.sh
```

固定版の基盤を取得し、一時的なComposeプロジェクトでS4S検証、MQTT受信、Observation History、認可、映像の結合試験を実行します。初期の `testbench` では模擬Web Serialと端末コードの試験も動きます。独自端末の読み取り部や新しいProfileは、自分の入力を実際の送信処理に渡す試験を追加します。基盤へのアクセスがない開発者は、上の公開検査と端末単体試験の結果を添え、採用担当者に結合試験を引き継げます。

### 5. 配布して最初のObservationを見る

`sport.json` の版に合う `vX.Y.Z` タグから、GitHub Actionsが試験用Releaseの `sport.zip` と `SHA256SUMS` を生成します。競技ReleaseをS4Sへ公開提案し、その定義をS2Sで採用して、対象インスタンスのPublisherを有効にします。[競技パッケージの採用手順](https://s2s.tmu.ac/sport-packages.html)

対応するUSB端末では、Device Ownerがポータルの「USBでDeviceを導入」から機種・Profileを選択し、登録承認後に書き込みます。「登録済みのDevice」でMQTT認証時刻とDB保存時刻を確認し、対象Teamに共有したSessionのLiveとObservation Historyで同じ観測を開きます。[Device登録と配布](https://s2s.tmu.ac/registration.html#publisher-catalog) · [この競技の導入・閲覧手順](docs/s2s/index.md)

### 6. 競技用のDashboardを作る

[Subscriber SDKの最小例](examples/subscriber/README.md)で、測位・未測位・6軸IMUの固定入力から、選手別の波形と軌跡を表示できます。表示項目と単位は [dashboard.json](s2s/subscribers/tracker-dashboard/v1/dashboard.json) にまとめます。利用先でSDKが有効なら、同じ部品を使って認可済みのLive・履歴を開き、競技独自のイベントを追加できます。
