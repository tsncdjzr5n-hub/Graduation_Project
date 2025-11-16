# CDN 加载问题解决方案

## 问题描述

ECharts 和 Cytoscape.js 无法从 CDN 加载，导致页面报错：
- `Tracking Prevention blocked access to storage`
- `ERR_CONNECTION_TIMED_OUT`
- `echarts is not defined`

## 解决方案

我已经更新了代码，现在会：
1. **使用多个 CDN 源**：如果第一个失败，自动尝试备用 CDN
2. **添加加载检查**：等待库加载完成后再初始化
3. **错误处理**：如果所有 CDN 都失败，显示友好提示

### 当前使用的 CDN 优先级：

1. **unpkg.com**（主要）
2. **bootcdn.net**（备用 - 国内CDN，速度快）

## 如果还是无法加载

### 方案 1：下载库文件到本地（推荐）

1. 下载 ECharts：
   - 访问：https://www.jsdelivr.com/package/npm/echarts
   - 下载 `echarts.min.js`
   - 放到项目根目录的 `static/js/` 文件夹

2. 下载 Cytoscape.js：
   - 访问：https://www.jsdelivr.com/package/npm/cytoscape
   - 下载 `cytoscape.min.js`
   - 放到 `static/js/` 文件夹

3. 修改 HTML：
   ```html
   <!-- 改为使用本地文件 -->
   <script src="/static/js/echarts.min.js"></script>
   <script src="/static/js/cytoscape.min.js"></script>
   ```

### 方案 2：配置本地静态文件服务

在 `src/backend/main.py` 中添加：

```python
from fastapi.staticfiles import StaticFiles

app.mount("/static", StaticFiles(directory="static"), name="static")
```

然后创建 `static/js/` 目录，把下载的库文件放进去。

### 方案 3：使用其他 CDN

可以尝试这些 CDN：

- **bootcdn**（国内，速度快）：`https://cdn.bootcdn.net/ajax/libs/echarts/5.4.3/echarts.min.js`
- **cdnjs**：`https://cdnjs.cloudflare.com/ajax/libs/echarts/5.4.3/echarts.min.js`
- **unpkg**：`https://unpkg.com/echarts@5.4.3/dist/echarts.min.js`

## 验证库是否加载

在浏览器控制台中输入：

```javascript
console.log('ECharts:', typeof echarts);
console.log('Cytoscape:', typeof cytoscape);
```

如果都显示 `function`，说明加载成功。

## 当前状态

我已经更新了代码，现在会自动：
- 尝试主要 CDN（unpkg）
- 如果失败，自动切换到备用 CDN（bootcdn）
- 检查库是否加载完成
- 显示友好的错误提示

**请刷新页面（Ctrl+F5）重试！**

