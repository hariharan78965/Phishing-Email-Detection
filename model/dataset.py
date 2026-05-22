"""
Labeled email dataset — 70 emails (35 phishing, 35 safe).
Label: 1 = Phishing, 0 = Safe
"""

EMAILS = [
    # ── PHISHING (label = 1) ──────────────────────────────────────────────────
    ("Urgent: Verify your account now. Your account has been compromised. "
     "Click here immediately to verify your identity or your account will be "
     "suspended. Login at http://secure-login-paypal.tk/verify?id=93821", 1),

    ("Your PayPal account is limited. We noticed suspicious activity. "
     "Please verify your account within 24 hours. http://paypal-update.ml/confirm "
     "Failure to do so will result in account closure.", 1),

    ("WINNER! You have been selected. Congratulations! You won $500 gift card. "
     "Claim your prize now at http://prize-claim.ga/win?ref=abc123 "
     "Enter your credit card details to receive your winnings.", 1),

    ("Action Required: Update your billing information immediately. "
     "Your payment method has expired. Visit http://netflix-billing.xyz/update "
     "to avoid service interruption.", 1),

    ("Security Alert: Unusual sign-in activity detected on your account. "
     "Click here to secure your account immediately "
     "http://account-security.ml/protect?token=xx99", 1),

    ("Your Amazon account will be closed. Provide your full name, address and "
     "social security number at http://amazon-verify.ga/secure "
     "to prevent suspension.", 1),

    ("IRS Tax Refund Notification. You are eligible for a tax refund of $3291. "
     "To claim provide your bank account number and SSN "
     "at http://irs-refund.tk/claim", 1),

    ("Free iPhone 15 Limited Time Offer! Selected for a FREE iPhone 15 Pro! "
     "Offer expires in 2 hours. Claim by entering credit card for shipping at "
     "http://free-iphone-offer.cf/claim", 1),

    ("Bank Account Suspended. Suspicious activity detected. "
     "Login immediately at http://bank-secure.ml/verify to restore access "
     "and avoid permanent account closure.", 1),

    ("Verify your email address immediately. Your verification has expired. "
     "Click to re-verify or your account will be deleted in 24 hours. "
     "http://email-verify.ga/confirm?user=secure", 1),

    ("Your Microsoft account password expired today. Reset now at "
     "http://microsoft-pass.tk/reset to maintain access. "
     "Failure to reset will lock you out permanently.", 1),

    ("Claim your Bitcoin reward. You have unclaimed Bitcoin in your wallet. "
     "Provide your private key at http://crypto-claim.cf/transfer "
     "to complete the transaction.", 1),

    ("DHL Shipment on Hold. Pay $5 customs fee at "
     "http://dhl-customs.tk/pay?id=X91 within 24 hours "
     "or your package will be returned to sender.", 1),

    ("Google Account Security Warning. Someone tried to sign in. "
     "Verify your identity now at http://google-secure.ml/verify?token=87abd "
     "or your account will be locked.", 1),

    ("DocuSign: Sign this document now. Access immediately at "
     "http://docusign-sign.cf/document?id=contract19 "
     "before it expires in 12 hours.", 1),

    ("Inheritance funds transfer. I am attorney representing late Mr. John Williams "
     "who left $4.5 million. Provide bank account details and SSN immediately "
     "to claim your inheritance.", 1),

    ("Chase Bank: Complete your verification. Provide your card number, CVV, "
     "and PIN at http://chase-verify.ga/secure "
     "to complete the mandatory security update.", 1),

    ("Claim your prize or lose $1000 today. URGENT: Click this link immediately. "
     "Verify your SSN and credit card number within 24 hours. "
     "http://prize.tk", 1),

    ("Your password expires in 1 hour. Update now at "
     "http://secure-update.cf/password to avoid losing access permanently. "
     "Act immediately.", 1),

    ("Netflix subscription cancelled due to failed payment. Reactivate now "
     "and provide your credit card at http://netflix-reactivate.ga/billing "
     "or lose your account history.", 1),

    ("FINAL NOTICE: PayPal detected fraud. Your funds of $4200 will be seized "
     "unless you verify at http://paypal-fraud.tk/verify "
     "with SSN and card details immediately.", 1),

    ("We have access to your computer. Pay $10000 in Bitcoin to "
     "http://btc-pay.cf/wallet within 48 hours or we will publish your data "
     "and notify your employer.", 1),

    ("Unusual login detected from Russia. Account now suspended. "
     "To restore access click http://account-restore.ml/secure "
     "and confirm your password and card number.", 1),

    ("Your unclaimed pension fund of GBP 42000 is ready. "
     "Provide bank account, sort code, and national insurance number to "
     "pension-release.ga/claim immediately.", 1),

    ("Once-in-a-lifetime investment in our offshore fund guarantees 40% returns. "
     "Transfer $5000 seed money via wire transfer now "
     "to secure your spot before midnight.", 1),

    ("Apple ID locked due to suspicious login attempts. "
     "Visit http://apple-unlock.ml/verify immediately and confirm "
     "your credit card and security questions.", 1),

    ("Congratulations! You won a 7-day Caribbean cruise. "
     "Claim at http://cruise-prize.ga/claim by providing your credit card "
     "for a $1 booking fee. Offer expires tonight!", 1),

    ("Your Social Security Number is compromised. Click "
     "http://ssa-alert.tk/verify to protect your identity "
     "and avoid arrest immediately.", 1),

    ("WhatsApp account expiring tomorrow. Verify your account at "
     "http://whatsapp-verify.ml/renew and provide your phone number and OTP.", 1),

    ("Job application next steps. Please fill out "
     "http://jobs-form.ml/apply with your SSN and bank details "
     "for background check processing immediately.", 1),

    ("Your Dropbox files will be deleted. Verify at "
     "http://dropbox-verify.tk/login immediately to prevent "
     "permanent deletion within 24 hours.", 1),

    ("FedEx delivery failed. Pay $3 redelivery fee at "
     "http://fedex-redeliver.ga/pay to reschedule.", 1),

    ("Zoom meeting from CEO. Confirm credentials at "
     "http://zoom-verify.ml/join to authenticate before the call.", 1),

    ("Final warning pay outstanding balance of $892. "
     "Pay at http://debt-collect.cf/pay or legal action in 48 hours.", 1),

    ("Exclusive limited offer: verify account at http://secure-login.tk "
     "and claim your reward. Credit card required. Expires soon. "
     "Urgent action required immediately.", 1),

    # ── SAFE (label = 0) ─────────────────────────────────────────────────────
    ("Monthly team standup Thursday 10am. Hi team, reminder our weekly standup "
     "is Thursday at 10am. Agenda: sprint review, blockers, and Q3 planning. "
     "Zoom link in calendar invite. See you then!", 0),

    ("Re: Project proposal feedback. Hi Sarah, thanks for sending the proposal. "
     "I reviewed it and it looks solid. A few minor comments in the attached doc. "
     "Let me know if you want to hop on a call.", 0),

    ("Your order has shipped ORD-7821. Great news! Your order has shipped and is "
     "on its way. Estimated delivery is Tuesday. "
     "Track your package at amazon.com/orders.", 0),

    ("Welcome to the team Alex! We are thrilled to have you join us. "
     "Your first day is Monday. Please review the onboarding documents attached "
     "and reach out if you have questions.", 0),

    ("Quarterly report ready for review. The Q2 report has been finalized "
     "and is ready on the shared drive. "
     "Please provide any comments by Friday.", 0),

    ("Dentist appointment reminder with Dr. Patel on Friday June 14th at 2:30pm. "
     "Please call us if you need to reschedule. "
     "Looking forward to seeing you!", 0),

    ("Flight confirmation Chicago to NYC. Flight UA2241 departs Chicago O'Hare "
     "at 7:45am and arrives JFK at 11:20am. "
     "Check in online at united.com 24 hours before departure.", 0),

    ("Your GitHub pull request was merged. PR feature/user-auth was successfully "
     "merged into main. CI pipeline passed all 142 tests. "
     "Great work on the implementation!", 0),

    ("Coffee chat next week? Hi Mark, great meeting you at the conference. "
     "Would love to grab coffee and chat more about your work in ML. "
     "Are you free any afternoon next week?", 0),

    ("Invoice from Acme Corp for consulting services rendered in May totaling $4800. "
     "Payment is due within 30 days. "
     "Thank you for your continued business.", 0),

    ("Board meeting notes June 12. Please find the notes from yesterday's board "
     "meeting attached. Key decisions: approved Q3 budget and set launch date.", 0),

    ("Happy Birthday from the team! Wishing you a wonderful day. "
     "We booked a table at Rosario's on Friday evening to celebrate. "
     "Hope you can make it at 7pm!", 0),

    ("Python Weekly Newsletter. This week: new features in Python 3.13, "
     "asyncio best practices, and top data science libraries. "
     "Read more at pythonweekly.com", 0),

    ("Budget approved for PyCon attendance. Up to $1500 for registration, "
     "flights, and hotel. Submit receipts through the expense portal as usual.", 0),

    ("Your AWS bill for May 2024 is $342.17. Top services: EC2 $187.40, "
     "S3 $62.80, RDS $91.97. Review at console.aws.amazon.com/billing.", 0),

    ("Research paper accepted. Your paper has been accepted for presentation "
     "at NeurIPS 2024. Camera ready due August 1st. Congratulations!", 0),

    ("New comment on your Stack Overflow post. Your answer has received 47 upvotes. "
     "Visit stackoverflow.com to view the discussion.", 0),

    ("Gym membership at FitLife expires July 1st. Renew online at fitlife.com/renew "
     "for $45 per month. No credit card update needed.", 0),

    ("Amazon package delivered today at 2:14pm left at the front door. "
     "Contact Amazon customer service if you have any issues.", 0),

    ("Team lunch Wednesday at noon. Thinking of trying that new Thai place on 5th. "
     "Reply to let me know if you can make it.", 0),

    ("Code review requested for OAuth2 login PR. Please review by EOD Thursday. "
     "Changes touch auth middleware and tests.", 0),

    ("Your Spotify Wrapped is ready! You listened to 23847 minutes of music. "
     "Top artist was Radiohead. Check your full stats in the Spotify app.", 0),

    ("Annual performance review cycle opens next Monday. Please complete your "
     "self-assessment by June 28. Manager will schedule a 1-on-1.", 0),

    ("Conference talk proposal accepted for DevFest 2024 in Austin September 21-22. "
     "Your talk Scaling ML Systems in Production was selected. Details to follow.", 0),

    ("Book club this Saturday at 7pm at Lisa's place. "
     "Discussing The Pragmatic Programmer chapters 8-12. "
     "BYOB and snacks to share.", 0),

    ("Domain example.com expires in 30 days. Login to namecheap.com to renew. "
     "No urgency but good to plan ahead.", 0),

    ("CI pipeline failed on step 3 of 7 building Docker image. "
     "Error: COPY failed file not found in build context. "
     "See full log at github.com for details.", 0),

    ("Expense reports for June are due by the 5th. "
     "Submit yours through Concur. Contact finance team with questions.", 0),

    ("Library book Deep Learning by Goodfellow is due back tomorrow. "
     "Renew online at library.edu or return it to avoid late fees.", 0),

    ("Today marks your 3rd work anniversary. We appreciate your contributions. "
     "The team is organizing a celebration for you on Friday afternoon!", 0),

    ("Following up on Q3 budget discussion from last week. Finance approved "
     "the revised figures. Please update project plans and resubmit by EOW.", 0),

    ("Reminder: All hands meeting is next Tuesday at 2pm in the main conference room. "
     "Agenda includes product roadmap review and team updates. See you there.", 0),

    ("Your subscription to GitHub Pro renews on July 15th for $4 per month. "
     "Manage your billing at github.com/settings/billing anytime.", 0),

    ("Sprint retrospective notes attached from yesterday's session. "
     "Key takeaways: improve code review turnaround and update documentation. "
     "Next retro is in two weeks.", 0),

    ("Friendly reminder that the team outing is this Friday at 6pm. "
     "We are meeting at the bowling alley on Oak Street. "
     "Let HR know if you cannot make it.", 0),
]
