# 2選手の波形を表示する

この例は[S2SのSubscriber SDK対応版](https://github.com/nii-ccrd/sinetstream-s2s/issues/102)を使います。従来の `TOOLKIT_COMMIT` は端末や競技パッケージの検査用です。SDKの画面は、対応するS2Sのビルドで追加確認します。

## 固定データで試す

Node.js 24 と Python 3 が使える環境で、S2S本体とこの競技リポジトリを隣に置きます。次の例はS2S本体の作業ディレクトリで実行します。作成する一時ディレクトリには配信用のファイルだけを入れます。

```sh
npm ci
npm run build:web
out=$(mktemp -d)
python3 ../sinetstream-s2s-sport-template/examples/subscriber/prepare.py "$out/viewer"
cp -R server/web/ui "$out/ui"
python3 -m http.server 4180 --bind 127.0.0.1 --directory "$out"
```

[ビューアを表示](http://127.0.0.1:4180/viewer/)して、次の3点を確認します。

1. 「選手 A」は測位ありと未測位の2件です。「未測位を記録」を押すと時間軸がその取得時刻に移ります。軌跡上で欠けた位置を補間しません。
2. 「選手 B」は6軸の生値です。`m/s2` と `count` でグラフを分け、チェックを外した選手の系列は消えます。
3. テーマを変更して再読み込みし、選択したテーマで同じ記録を確認します。

[prepare.py](prepare.py) は、このリポジトリのS4S正常例3件と [dashboard.json](../../s2s/subscribers/tracker-dashboard/v1/dashboard.json) から固定の `fixed.json` を生成します。別選手を表すため2台目のUUIDとEntityだけを置き換えます。実際の選手・座標・資格情報を例に含めないでください。

## 利用先インスタンスで開く

[S2S](https://github.com/nii-ccrd/sinetstream-s2s/tree/main/packages/subscriber-web)が、認可・履歴の読み込み・WSS再接続・動画の再生を担当します。`dashboard.json` の `inputs` と `signals` は採用したS4Sの項目と単位に合わせ、`audiences` に表示範囲ごとの既定画面と部品を宣言します。`subscriber.json` は従来の共有モジュールへの参照です。競技名を変えたら `inputs` と `prepare.py` の入力例も更新してください。

1. SDK対応のS2Sで競技のSubscriberを採用し、有効にします。競技の設定ファイルだけで標準のポータル画面を構成できます。
2. 独自分析を試すときだけ、動作を確認した [index.html](index.html) と [subscriber.js](subscriber.js) を、管理者が利用先と同じオリジンの `/viewer/` に配置します。利用者と同じ権限で動くコードなので内容をレビューしてください。競技ZIPに含まれるスクリプトは自動で実行されません。
3. `/portal` でログインし、開ける記録のSessionとTeamのUUIDを確認します。`/viewer/?session=SessionのUUID&team=TeamのUUID&view=athlete` を開くと、その選手の記録を表示します。`view=coach` は担当範囲に限定されます。未承認のTeamではエラーとなり、固定入力へは切り替わりません。
4. `mark(row)` を競技独自のイベント検出処理に変更できます。公開観戦ページでは選手用APIや生のObservationを利用せず、管理者が公開した観戦URLを使います。

実データを標準部品だけで表示する場合は次のHTMLでも始められます。使うインスタンスが提供するファイルを指定します。

```html
<link rel="stylesheet" href="/ui/theme.css">
<link rel="stylesheet" href="/ui/dashboard.css">
<script type="module" src="/ui/packages/subscriber-web/index.js"></script>
<s2s-dashboard session="SessionのUUID" team="TeamのUUID" view="athlete"></s2s-dashboard>
```
