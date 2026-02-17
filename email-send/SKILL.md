# 邮件发送 Skill

基于 Python 的邮件发送工具，支持 SMTP 协议发送邮件。

## 功能

- ✉️ 发送文本邮件
- 📎 支持添加附件
- 👥 支持群发邮件

## 配置

| 配置项 | 值 |
|--------|-----|
| SMTP 服务器 | smtp.163.com |
| SMTP 端口 | 465 (SSL) |
| 发件人 | nanobot_agent@163.com |

## 使用方法

### 命令格式

```bash
python scripts/email_send.py -t <收件人> -s <主题> -b <正文> [-a <附件路径>]
```

### 参数说明

| 参数 | 简写 | 说明 | 必填 |
|------|------|------|------|
| --to | -t | 收件人邮箱 | ✅ |
| --subject | -s | 邮件主题 | ✅ |
| --body | -b | 邮件正文 | ✅ |
| --attachment | -a | 附件路径 | ❌ |

### 使用示例

```bash
# 发送简单邮件
python scripts/email_send.py -t "test@example.com" -s "测试邮件" -b "你好，这是一封测试邮件"

# 发送带附件的邮件
python scripts/email_send.py -t "test@example.com" -s "报告" -b "请查收附件" -a "report.pdf"

# 发送给多人（用逗号分隔）
python scripts/email_send.py -t "a@test.com,b@test.com" -s "会议通知" -b "明天上午10点开会"
```

## 依赖安装

```bash
pip install smtplib email
```

(标准库无需安装)

## 注意事项

- 授权码不是邮箱登录密码，而是 SMTP 专用授权码
- 如需更换发件人，请修改 `scripts/email_send.py` 中的配置
