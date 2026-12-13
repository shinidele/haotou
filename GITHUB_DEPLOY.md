# 自动部署：GitHub Actions → Cloudflare Pages

目标：以后改代码只需要 `git push`，线上 `https://haotou.pages.dev/` 自动更新，不再打开 Cloudflare 上传。

## 已经准备好的文件

- `.github/workflows/deploy-pages.yml`
- `tools/build-dist.js`
- `.gitignore` 已忽略 `dist/`、`.chrome-profile/`、`data/raw/`

工作流每次会：

1. 安装 Python；
2. 运行 `python tools/build_frontend_data.py`，从 `data/companies.json` 生成 `assets/data.js`；
3. 运行 `node tools/build-dist.js`，生成干净的 `dist/`；
4. 用 Wrangler 部署到现有 Pages 项目 `haotou`。

## 第一步：创建 GitHub 仓库

在 GitHub 新建一个空仓库，例如：

```text
https://github.com/<你的用户名>/haotou
```

不要勾选 “Add a README”，本地已经有文件。

本地执行：

```powershell
cd D:\WorkStation\haotou
git remote add origin https://github.com/<你的用户名>/haotou.git
git branch -M main
git push -u origin main
```

## 第二步：创建 Cloudflare API Token

1. Cloudflare Dashboard → 右上角头像 → **My Profile**；
2. **API Tokens** → **Create Token**；
3. 选 **Create Custom Token**；
4. 名称：`haotou-pages-deploy`；
5. Permissions：
   - **Account** → **Cloudflare Pages** → **Edit**
6. Account Resources：Include → 你的账号；
7. 创建并复制 Token（只显示一次）。

## 第三步：拿 Account ID

Cloudflare Dashboard 右侧栏，或 Workers & Pages 概览页可以看到 **Account ID**。  
也可以运行：

```powershell
npx wrangler whoami
```

## 第四步：配置 GitHub Secrets

GitHub 仓库 → **Settings** → **Secrets and variables** → **Actions** → **New repository secret**：

| Name | Value |
| --- | --- |
| `CLOUDFLARE_API_TOKEN` | 第二步的 Token |
| `CLOUDFLARE_ACCOUNT_ID` | 你的 Account ID |

不要把 Token 写进代码或提交到仓库。

## 第五步：触发部署

任选一种：

- 往 `main` 分支 `git push`；
- GitHub → **Actions** → **Deploy to Cloudflare Pages** → **Run workflow**。

第一次跑完后：

- Actions 显示绿色；
- Cloudflare Pages 项目 `haotou` 出现新 Deployment；
- `https://haotou.pages.dev/` 更新。

## 以后改内容

```powershell
# 改代码 / 数据
git add .
git commit -m "update companies"
git push
```

工作流自动完成构建和部署，不需要再手动上传。

## 如果项目名不是 haotou

修改 `.github/workflows/deploy-pages.yml` 最后一行：

```yaml
command: pages deploy dist --project-name=你的项目名
```

## 不想用 GitHub 的替代方案

每次本地执行一条命令，也不需要打开 Cloudflare 上传：

```powershell
cd D:\WorkStation\haotou
node tools/build-dist.js
npx wrangler pages deploy dist --project-name=haotou
```

但这仍然是手动触发；GitHub Actions 才是真正的自动更新。
