# 企业库导出接入说明

> 500 家已补齐；本目录保留，供后续新增公司或链接维护使用。

目标：通过企业库导出补齐官网/招聘入口。

## 需要你导出的字段

从企查查 / 天眼查 / 其他企业库导出时，至少需要：

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| 企业名称 | 是 | 与 `missing_198.csv` 的 `name` 一致最好 |
| 官网 | 是 | 企业官网，不要填第三方平台 |
| 招聘网址 | 否 | 有独立招聘页就填；没有就留空，用官网兜底 |
| 来源 | 否 | 例如 `qcc`、`tianyancha`、`manual` |
| 备注 | 否 | 例如“官网人才招聘栏目” |

## 最快方式

1. 打开 `company_websites_template.csv`；
2. 在 `officialWebsite` 列填官网；
3. 如果知道招聘页，再填 `careersUrl`；
4. 保存为 UTF-8 CSV（或 xlsx 另存为 CSV）；
5. 放到 `data/import/company_websites_template.csv`；
6. 运行：

```powershell
python tools/import_enterprise_csv.py
python tools/verify_links.py
```

如果 `careersUrl` 为空，导入脚本会把 `officialWebsite` 作为「官网入口」，不会伪造直达招聘页。

## 从企查查/天眼查导出

- 企查查：企业详情里「官网」字段；批量导出时选“企业名称、统一社会信用代码、官网、联系电话、地址”。
- 天眼查：企业详情 `websiteList` / 官网字段；批量导出时保留企业名称和官网。
- 年报信息里的「网站或网店信息」也可以作为官网来源。

## 从 API 接入

如果你有企业库 API，优先提供：

- API 提供方（企查查/天眼查/阿里云市场等）
- 接口地址
- 鉴权方式（AppKey/Token）
- 单次返回字段示例
- 调用配额

不要直接把密钥发在公开聊天里；可以放到本机环境变量，例如 `QCC_KEY`，我再写对应的 fetcher。
