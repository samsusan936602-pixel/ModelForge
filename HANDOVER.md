# ModelForge — 交接文档

## 项目概况

**项目名称：** ModelForge  
**定位：** 模型制作工具垂直电商站（Hobby Tools，非玩具）  
**公司：** PEREVA MERCANTILE LLC, Pocatello, Idaho, USA  
**技术栈：** 纯静态站 HTML5 + CSS3 + Vanilla JS，无框架，无构建工具  
**后端预留：** `assets/js/api.js` 封装 fetch wrapper；将 `MODELFORGE_API_CONFIG` 的 `mode` 设为 `live` 并配置 `baseURL` 后接入真实 API

## 当前状态

### 文件统计
- HTML 页面：17个（含 404.html）
- JS 模块：8个（data.js, api.js, auth.js, cart.js, products.js, checkout.js, animations.js, app.js）
- CSS 文件：6个（variables, base, components, animations, pages, style）
- Python 脚本：3个（scraper/ 目录下）
- 产品图片：94张（每张唯一，DuckDuckGo 真实商品图）
- 分类封面：5张（各分类下产品图，唯一）
- 其他图片：Hero 1张 + Banner 6张
- 总文件数：154个，总大小：22.2 MB

### 产品数据
- 94个产品（原95个，PT-074 Rotating Paint Carousel 因无唯一图片已删除）
- 6个分类：precision-tools(20), painting(20), workspace(18), storage(15), display(16), bundles(5)
- 每个产品1张唯一真实图片，MD5哈希验证无重复
- 0个CDN依赖，0个AI生成图片

### 功能清单
- [x] 首页：Hero粒子动画 + 6分类卡片 + 爆款横滑 + 4步流程 + 精选产品 + 统计 + 用户评价 + 订阅
- [x] 商店页：分类筛选 + 子分类 + 价格区间(min/max) + 排序 + 面包屑 + 骨架屏加载
- [x] 产品详情：3图画廊 + 变体选择 + 数量 + Tab(描述/规格/评论/运输) + 相关产品
- [x] 购物车：数量调整 + 删除 + 小计/运费/税/总计 + 优惠码
- [x] 结账：3步(信息→运输→支付) + SSL安全徽章 + 支付图标选择 + 下单loading + 成功页(订单号+金额)
- [x] 登录/注册：分屏布局 + 表单验证 + 社交登录按钮
- [x] 搜索：Header搜索栏(桌面) + Mobile nav搜索框(移动端)，实时下拉结果
- [x] 动画：Scroll reveal + Parallax + 粒子 + 3D倾斜 + 数字递增 + Shimmer骨架
- [x] 无障碍：`prefers-reduced-motion` + WCAG AA对比度 + ARIA labels
- [x] 政策：7天退换货 + CCPA隐私 + Idaho/Bannock County 管辖 + Hobby Tools定位
- [x] 支付图标：7个纯SVG（Visa/MC/Amex/PayPal/ApplePay/GooglePay/ShopPay）
- [x] 404页面 + Favicon + OG标签

### 合规要求
- 退换货：**7天**（非30天）
- 公司：PEREVA MERCANTILE LLC, Pocatello, Idaho, USA
- 行业定位：Creative Hobby / Tools（非 Toys）
- 免运费：$75以上
- 税费：当前 mock 不计算固定税率；支付处理器接入后按收货地址自动计算
- 不卖：喷漆、化学胶水、大型模型套件

## 后续工作建议

### 优先级 P0（核心功能）
1. **接入后端 API** — 设置 `MODELFORGE_API_CONFIG = { mode: 'live', baseURL: '...' }`，实现真实用户注册/登录/订单
2. **支付网关集成** — Stripe / PayPal SDK 接入，替换 mock checkout
3. **真实产品库存管理** — 后端管理 SKU、库存、价格同步

### 优先级 P1（体验优化）
4. **产品多图** — 每个产品补充3-5张实拍图（不同角度/使用场景）
5. **分页/无限滚动** — Shop 页 94 个产品一次加载，应分页
6. **产品评论系统** — 后端评论 API + 前端评论展示
7. **搜索优化** — 添加搜索建议、搜索历史、分类筛选

### 优先级 P2（增长）
8. **SEO优化** — 每个产品页 JSON-LD 结构化数据、动态 meta description
9. **邮件营销** — Newsletter 接入 Mailchimp/Klaviyo
10. **社交登录** — Google/Apple OAuth 实际接入
11. **愿望清单** — 收藏功能 + localStorage
12. **最近浏览** — 浏览历史记录

### 优先级 P3（运营）
13. **CMS后台** — 产品/订单/用户管理面板
14. **分析埋点** — Google Analytics 4 + Facebook Pixel
15. **A/B测试** — 首页 Hero 文案、CTA 按钮、价格展示
16. **多语言** — i18n 支持（日/英双语，Gunpla 市场日本占比高）

## 本地运行

```bash
cd E:\web\web21
python -m http.server 8080
# 访问 http://localhost:8080
```

或直接双击 `index.html` 用浏览器打开。

## 爬虫使用

```bash
cd E:\web\web21
pip install ddgs requests beautifulsoup4

# 全量抓取（重新下载所有产品图片）
python scraper/ddg_scrape.py

# 补抓缺失图片 + 写入 data.js
python scraper/final_scrape.py

# 更新分类封面
python scraper/fix_categories.py
```

## Codex 后续提示词

```
我有一个已完成的静态电商网站项目 ModelForge（模型制作工具垂直站），位于 E:\web\web21。

项目现状：
- 纯静态站：17个HTML页面 + 8个JS模块 + 6个CSS文件
- 94个产品，每个有唯一真实商品图片（DuckDuckGo搜索抓取）
- 完整前端功能：购物车、结账、登录注册、搜索、筛选、动画
- 后端接口已预留（api.js），当前用 localStorage mock
- 政策合规：7天退换货、CCPA、Idaho/Bannock County 管辖
- 技术栈：HTML5 + CSS3 + Vanilla JS，无框架

请阅读 AGENTS.md 了解完整项目信息。

我需要你帮我做以下后续工作：
[在此描述具体任务]
```
