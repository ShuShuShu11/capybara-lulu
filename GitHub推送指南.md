# GitHub 推送方式说明

## 方式一：嵌入凭据的 URL（不推荐）

### 原理

在 remote URL 中直接包含用户名和 Personal Access Token：

```
https://用户名:令牌@github.com/用户名/仓库.git
```

### 使用方法

```bash
# 设置带凭据的 remote
git remote set-url origin https://ShuShuShu11:ghp_xxxxxxxxxxxx@github.com/ShuShuShu11/capybara-lulu.git

# 推送（无需额外输入）
git push origin master
```

### 问题

- 代理服务器可能对 URL 中的 `@` 符号特殊处理
- 令牌在 URL 中明文传输，容易泄露（在日志、进程列表中可见）
- 每次连接都要传输凭据，容易触发代理限制
- **推送成功率低**

---

## 方式二：Credential Helper（推荐）

### 原理

使用 Git 内置的凭据存储系统，推送时让 Git 自动从存储中获取凭据：

```
https://github.com/用户名/仓库.git  （干净URL）
                ↑
        Git 自动从 credential helper 获取令牌
```

### 使用方法

**1. 配置凭据存储（只需一次）**

```bash
git config --global credential.helper store
```

**2. 第一次推送时输入凭据**

```bash
git push origin master
# Username: ShuShuShu11
# Password: ghp_xxxxxxxxxxxx
```

**3. 之后推送无需再输入**

凭据已保存在 `~/.git-credentials` 文件中。

### 清除已存储的凭据（如需更换）

```bash
# Windows
git credential reject
# 或手动删除 %USERPROFILE%\.git-credentials 文件

# Linux/Mac
rm ~/.git-credentials
```

---

## 两种方式对比

| 对比项 | 方式一（嵌入URL） | 方式二（Credential Helper） |
|--------|-------------------|----------------------------|
| 推送成功率 | 低（易被代理拦截） | 高 |
| 令牌安全性 | 差（暴露在URL和日志中） | 好（仅存储在本地文件） |
| 配置复杂度 | 简单（直接改URL） | 稍复杂（需配置helper） |
| 需每次输入 | 否 | 否（首次后自动） |

---

## VSCode 中是否可用？

**方式一（嵌入URL）**：
- ❌ 不推荐，VSCode 的 Git 集成可能无法正确处理带凭据的 URL
- VSCode 终端中执行推送仍会失败

**方式二（Credential Helper）**：
- ✅ 完全可用
- VSCode 的 Source Control 面板直接使用系统 Git 配置
- 推送时 Git 自动使用存储的凭据，无需额外操作

---

## 完整配置步骤（方式二）

```bash
# 1. 进入项目目录
cd C:/Users/evil/Desktop/project/lululu

# 2. 设置干净 URL（无嵌入凭据）
git remote set-url origin https://github.com/ShuShuShu11/capybara-lulu.git

# 3. 启用凭据存储
git config --global credential.helper store

# 4. 首次推送，输入用户名和 Token
git push origin master
# Username: ShuShuShu11
# Password: ghp_xxxxxxxxxxxx

# 5. 之后推送无需输入
git push origin master
```

---

## 注意事项

- **Token 有效期**：GitHub Personal Access Token 默认无有效期，但建议定期更换
- **安全提醒**：不要将 Token 提交到代码仓库或分享给他人
- **代理设置**：如果网络需要代理，确保代理配置正确：
  ```bash
  git config --global http.proxy http://127.0.0.1:端口
  git config --global https.proxy http://127.0.0.1:端口
  ```