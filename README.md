# 青空文庫の作品一覧

著作権の切れた文学作品などを無料で読める電子図書館[青空文庫](https://www.aozora.gr.jp/)の、作品の一覧です。青空文庫が公開する「公開中 作家別作品一覧拡充版」から作り、毎週取得し直します。

## テーブル

| テーブル | 内容 |
| --- | --- |
| `catalog.works` | 作品の題名・分類・初出・文字遣い・公開日と、本文の URL |
| `catalog.people` | 著者や翻訳者の名前・よみ・生没年 |
| `catalog.work_people` | 作品と人物の対応と、著者・翻訳者などの役割 |
| `catalog.source_books` | 作品を入力するときにもとにした本 |
| `catalog.source_files` | 取得したファイル |

## 使い方

著者の名前から作品を探す。名前は姓と名の間に空白が入ります:

```sql
SELECT w.title, w.first_publication, w.html_url
FROM aozora_bunko.catalog.works AS w
JOIN aozora_bunko.catalog.work_people AS wp USING (work_id)
JOIN aozora_bunko.catalog.people AS p USING (person_id)
WHERE p.name = '夏目 漱石' AND wp.role = '著者'
ORDER BY w.title_sort_key;
```

分類の名前ごとに作品を数える:

```sql
SELECT c.name, count(*) AS works
FROM (SELECT unnest(ndc_codes) AS ndc9_code FROM aozora_bunko.catalog.works)
JOIN jla.ndc9.classes AS c USING (ndc9_code)
GROUP BY c.name
ORDER BY works DESC
LIMIT 20;
```

## 注意

- `is_copyrighted` は日本の著作権法での扱いです。ほかの国では扱いが違うことがあります
- 著作権の残る作品の本文は、私的使用の範囲を超えて使うときに著作権者の許しが必要です

## 出典と利用条件

[青空文庫](https://www.aozora.gr.jp/)の作品一覧を加工しています。作品一覧は[青空文庫収録ファイルの取り扱い規準](https://www.aozora.gr.jp/guide/kijyunn.html)により、[クリエイティブ・コモンズ 表示 4.0 国際](https://creativecommons.org/licenses/by/4.0/deed.ja)で提供されています。利用するときは青空文庫の出典を示してください。

## ライセンス

このリポジトリのコードのライセンスは [MIT](LICENSE.md) です。データには適用されません。データの利用条件は、出典の説明を確認してください。
