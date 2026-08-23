# Django migration運用課題

Python 3.14.7、Django 6.0.8、Psycopg 3.3.4、PostgreSQL 18.6を使い、既存商品dataを保全しながらschemaを段階変更するstarter repositoryです。

## 課題

`0001_initial`は共有済みとして変更せず、新しいmigrationを追加してください。

- `status`をnullableで追加する
- `RunPython`で既存rowを`active`へbackfillし、逆operationも定義する
- `status`をNOT NULLへ変更する
- `product_code`を`sku`へRenameFieldで変更する
- 最終modelをmigration stateへ一致させる
- `0001`への逆適用後に最新状態へ再適用してdataを保全する

## 実行

`.env.example`と同じ5変数を設定し、次を実行します。

```bash
$ python manage.py showmigrations migration_catalog --plan
$ python manage.py sqlmigrate migration_catalog 0004
$ python manage.py migrate
$ python manage.py migration_report
```

## 判定

```bash
$ pytest
$ ruff check .
$ python manage.py makemigrations --check --dry-run
```

starterでは初期modelの1 caseが成功し、migration要件の2 caseが失敗します。全3 caseが成功し、driftがなく、`migration_report`で最終dataを確認できれば合格です。
