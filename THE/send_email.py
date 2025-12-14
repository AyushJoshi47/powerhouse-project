import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

def send_welcome_email(to_email, user_name):
    """
    Send a welcome email to a new user with HTML formatting.
    
    Args:
        to_email (str): Recipient's email address
        user_name (str): User's name for personalization
    """
    # Email configuration
    from_email = "powerhouse.goal@gmail.com"
    from_password = "xyeafjeuxthnpheu"
    smtp_server = "smtp.gmail.com"
    smtp_port = 587
    
    # HTML email template
    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <title>Welcome to Powerhouse</title>
        <style>
            body {{
                margin: 0;
                padding: 40px 20px;
                background: linear-gradient(135deg, #f5f7fa 0%, #e8edf2 100%);
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                color: #2c3e50;
            }}
            .container {{
                max-width: 600px;
                margin: auto;
                background-color: #ffffff;
                border-radius: 12px;
                padding: 40px 50px;
                box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
                border: 1px solid #e1e8ed;
            }}
            .powerhouse {{
                text-align: center;
                font-size: 42px;
                font-weight: 900;
                color: #c41e3a;
                margin: 0 0 30px 0;
                font-family: 'Segoe UI Black', sans-serif;
                letter-spacing: -0.5px;
            }}
            .welcome-text {{
                text-align: left;
                font-size: 16px;
                line-height: 1.8;
                margin-bottom: 30px;
                color: #34495e;
            }}
            .welcome-text p {{
                margin: 12px 0;
            }}
            .greeting {{
                font-size: 20px;
                font-weight: 700;
                color: #2c3e50;
                margin-bottom: 15px;
            }}
            .intro {{
                font-size: 15px;
                color: #5a6c7d;
            }}
            .welcome-text strong {{
                font-weight: 700;
                color: #c41e3a;
            }}
            .highlight-small {{
                font-size: 14px;
                font-weight: 600;
                color: #7f8c8d;
                text-transform: uppercase;
                letter-spacing: 0.5px;
            }}
            .cta-container {{
                text-align: center;
                margin: 35px 0;
            }}
            .cta {{
                font-family: 'Segoe UI', sans-serif;
                background: #c41e3a;
                color: white;
                padding: 14px 35px;
                border: none;
                border-radius: 6px;
                font-size: 16px;
                cursor: pointer;
                text-decoration: none;
                display: inline-block;
                font-weight: 600;
                position: relative;
                overflow: hidden;
                transition: all 0.3s ease;
                box-shadow: 0 4px 12px rgba(196, 30, 58, 0.25);
            }}
            .cta:hover {{
                background: #a01729;
            }}
            .cta::after {{
                content: "";
                position: absolute;
                bottom: 0;
                left: 0;
                height: 2px;
                width: 0;
                background: white;
                transition: width 0.4s ease;
            }}
            .cta:hover::after {{
                width: 100%;
            }}
            .footer {{
                margin-top: 40px;
                padding-top: 25px;
                border-top: 1px solid #e1e8ed;
                text-align: center;
                font-size: 13px;
                color: #95a5a6;
            }}
            .divider {{
                height: 1px;
                background: linear-gradient(90deg, transparent, #e1e8ed, transparent);
                margin: 25px 0;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1 class="powerhouse">POWERHOUSE</h1>

            <div class="welcome-text">
                <p class="greeting">Welcome aboard, <strong>{user_name}</strong>!</p>
                
                <p class="intro">Hi {user_name},</p>
                
                <p>We're thrilled to have you join the <strong>Powerhouse</strong> community!</p>
                
                <div class="divider"></div>
                
                <p>Your journey to <strong>strength</strong>, <strong>balance</strong>, and <strong>fitness</strong> begins now.</p>
                
                <p><span class="highlight-small">next steps:</span><br>
                Head over to your dashboard, create a goal, and take that first powerful step on your fitness journey.</p>
            </div>

            <div class="cta-container">
                <a href="https://yourdomain.com/dashboard" class="cta">Go to Dashboard</a>
            </div>

            <div class="footer">
                <p>© 2025 Powerhouse. All rights reserved.</p>
                <p style="margin-top: 8px; font-size: 12px;">Empowering your fitness journey, one rep at a time.</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    # Compose the email message
    msg = MIMEMultipart('alternative')
    msg['Subject'] = "Welcome to Powerhouse!"
    msg['From'] = from_email
    msg['To'] = to_email
    
    # Attach HTML content
    part = MIMEText(html_content, 'html')
    msg.attach(part)
    
    # Send the email
    try:
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(from_email, from_password)
        server.sendmail(from_email, to_email, msg.as_string())
        server.quit()
        print(f"✓ Welcome email sent successfully to {to_email}")
        return True
    except Exception as e:
        print(f"✗ Failed to send email to {to_email}: {e}")
        return False


# Example usage
if __name__ == "__main__":
    # Test the function
    send_welcome_email("user@example.com", "John Doe")