#!/usr/bin/env python3
"""
邮件发送脚本
支持通过 SMTP 发送邮件
"""

import smtplib
import argparse
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders

# ============ 配置区域 ============
SMTP_SERVER = "smtp.163.com"
SMTP_PORT = 465
SENDER_EMAIL = "nanobot_agent@163.com"
SENDER_PASSWORD = "APxdtcDrvjDJHU4P"  # 163邮箱授权码
# =================================


def send_email(to_list, subject, body, attachment_path=None):
    """
    发送邮件
    
    Args:
        to_list: 收件人列表（字符串，用逗号分隔或单个邮箱）
        subject: 邮件主题
        body: 邮件正文
        attachment_path: 附件路径（可选）
    
    Returns:
        bool: 发送是否成功
    """
    # 解析收件人列表
    if "," in to_list:
        recipients = [email.strip() for email in to_list.split(",")]
    else:
        recipients = [to_list.strip()]
    
    # 创建邮件对象
    msg = MIMEMultipart()
    msg['From'] = SENDER_EMAIL
    msg['To'] = ", ".join(recipients)
    msg['Subject'] = subject
    
    # 添加邮件正文
    msg.attach(MIMEText(body, 'plain', 'utf-8'))
    
    # 添加附件（如果提供）
    if attachment_path and os.path.exists(attachment_path):
        with open(attachment_path, 'rb') as attachment:
            part = MIMEBase('application', 'octet-stream')
            part.set_payload(attachment.read())
        encoders.encode_base64(part)
        filename = os.path.basename(attachment_path)
        part.add_header(
            'Content-Disposition',
            f'attachment; filename= {filename}'
        )
        msg.attach(part)
        print(f"📎 已添加附件: {filename}")
    
    # 连接 SMTP 服务器并发送
    try:
        print(f"[*] Connecting to {SMTP_SERVER}:{SMTP_PORT}...")
        server = smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT)
        print("[+] Connected")
        
        print("[*] Logging in...")
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        print("[+] Logged in")
        
        print(f"[*] Sending email to: {', '.join(recipients)}...")
        server.sendmail(SENDER_EMAIL, recipients, msg.as_string())
        print("[+] Email sent successfully!")
        
        server.quit()
        return True
        
    except smtplib.SMTPAuthenticationError:
        print("[-] Authentication failed! Please check username and授权码")
        return False
    except smtplib.SMTPException as e:
        print(f"[-] SMTP Error: {e}")
        return False
    except Exception as e:
        print(f"[-] Failed: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(description='发送邮件工具')
    parser.add_argument('-t', '--to', required=True, help='收件人邮箱')
    parser.add_argument('-s', '--subject', required=True, help='邮件主题')
    parser.add_argument('-b', '--body', required=True, help='邮件正文')
    parser.add_argument('-a', '--attachment', help='附件路径（可选）')
    
    args = parser.parse_args()
    
    send_email(args.to, args.subject, args.body, args.attachment)


if __name__ == "__main__":
    main()
