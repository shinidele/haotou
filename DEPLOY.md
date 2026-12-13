# Cloudflare Pages 上传说明

当前线上地址：https://haotou.pages.dev/

> **注意：不要用 Workers 的 “Upload and deploy”。**  
> 那会创建一个 `*.workers.dev` 的 Worker，静态资源目录可能不会被正确路由，表现为 HTML 能打开但 `assets/styles.css`、`assets/app.js` 404。  
> 请在创建页面底部点 **“Need to use the legacy Pages workflow? Continue to Pages”**，走 Pages 的 Upload assets。

## 不要上传整个项目文件夹

Cloudflare Pages 单文件上限 **25 MiB**。整个项目里的 `.chrome-profile` 包含多个 `model.tflite`，会触发：

```text
1 file larger than the file size limit of 25 MiB
```

## 上传这个目录

只上传 `dist/` 里的 14 个文件：

```text
dist/
├── 404.html
├── favicon.svg
├── feedback.html
├── index.html
├── privacy.html
├── robots.txt
├── sitemap.xml
├── sources.html
├── _headers
└── assets/
    ├── analytics.js
    ├── app.js
    ├── config.js
    ├── data.js
    └── styles.css
```

总体积约 **0.41 MB**，最大单文件 `assets/data.js` 约 **286 KB**。

## 直接上传

1. 打开 `D:\WorkStation\haotou\dist`；
2. 全选里面的文件和 `assets` 文件夹；
3. 拖到 Cloudflare Pages 的 Upload 区域；
4. 确认页面列表里 `index.html` 在根目录，不是 `dist/index.html`；
5. 点击 Deploy。

## 命令行上传

```powershell
npx wrangler pages deploy dist --project-name=haotou
```

把 `haotou` 换成你的 Pages 项目名。

## 部署后

拿到 `https://<project>.pages.dev` 后，需要替换：

- `dist/index.html` 的 canonical、`og:url`
- `dist/privacy.html`、`dist/sources.html` 的 canonical
- `dist/sitemap.xml`
- `dist/robots.txt`

然后重新上传一次，或执行上面的 wrangler 命令。

## 不建议

- 不要上传 `.chrome-profile/`
- 不要上传 `data/raw/`
- 不要上传 `docs/screenshots/`
- 不要上传 `PRD.md`、`README.md`、`LAUNCH.md`
- 不要把 `serve.js` 传到生产目录

这些文件不影响网站运行，只会拖慢上传或触发大小限制。
