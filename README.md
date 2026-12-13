# 好投 HAOTOU

国家级名单公司招聘导航。500 家已全部收录，链接分级核验持续进行。

线上地址：https://haotou.pages.dev/

## 当前状态

| 项目 | 结果 |
| --- | --- |
| 公司总数 | 500 家 |
| 所有制 | 央国企 103、私企 321、外企 76 |
| 行业 | 17 类 |
| 有官方入口 | 500 家 |
| HTTP 核验通过 | 436 家 |
| 官网入口（HTTP 反爬/SSL） | 64 家 |
| 待人工复核 | 0 家 |
| 剩余待补 | 0 家 |

500 家数据集已全部有官方入口；436 家核验通过，64 家按官网入口展示（HTTP 反爬/SSL），0 家待复核。

公司卡只展示：行业、所有制、来源名单、`实习入口` / `秋招入口`、官方入口类型。  
不展示岗位方向、运营浓度、校招/社招标签。

## 本地运行

```powershell
node serve.js
# http://127.0.0.1:8765
```

不要直接双击 `index.html`，部分浏览器会对本地文件限制数据加载。

## 部署

上线前逐项过 [LAUNCH.md](LAUNCH.md)。

自动部署（GitHub Actions → Pages）见 [GITHUB_DEPLOY.md](GITHUB_DEPLOY.md)。

Cloudflare Pages：

- Framework preset：None
- Build command：留空
- Build output directory：`/`
- 自定义域名后开启 HTTPS

上线前：

1. `assets/config.js` 已填 Umami Cloud 的 `websiteId`；
2. 64 家官网入口的 HTTP 反爬/SSL 持续抽检；
3. 在 `assets/config.js` 填 `HAOTOU_FEEDBACK_URL`（金数据/腾讯问卷公开链接）；
4. 完成 500 家链接抽检后再对外。

## 数据文件

| 文件 | 用途 |
| --- | --- |
| `data/companies.json` | 500 家已选公司 |
| `data/launch300.json` | 300 家阶段版（保留备查） |
| `data/coverage.json` | 500 家覆盖率 |
| `data/launch300_coverage.json` | 300 家阶段覆盖率 |
| `data/launch300_link_check.json` | 300 家阶段链接核验结果 |
| `data/sources.json` | 名单源登记 |
| `data/README.md` | 数据规范与发布门槛 |

## 企业库导出（500 家已补齐，模板保留备查）

模板在 `data/import/company_websites_template.csv`，只填两列：

- `officialWebsite`：企业官网；
- `careersUrl`：有独立招聘页就填，没有就留空。

填完运行：

```powershell
python tools/import_enterprise_csv.py
python tools/verify_links.py
```

详细说明见 `data/import/README.md`。

## 埋点

`assets/analytics.js` 提供 `window.haotouTrack(event, props)`：

- 默认写入 `window.dataLayer`，不发送网络请求；
- 配置 `websiteId` 后自动加载 Umami Cloud；
- 已接入：`page_view`、`search`、`filter_change`、`group_change`、`group_expand`、`outbound_click`、`favorite_add`、`favorite_remove`、`tracker_open`、`status_change`、`export_csv`、`random_company`；
- 不采集姓名、手机号、简历、看板备注。

调试：打开 `?debug=1`，在 console 查看事件。

## 已知缺口

- 64 家按官网入口展示，HTTP 403/SSL/反爬需要在真实浏览器中抽检；
- 反馈页已就绪，但 `HAOTOU_FEEDBACK_URL` 还是空的；
- Umami 已配置；反馈表单链接仍待补。
