from flask import Flask, render_template, request

app = Flask(__name__)

# Each solution has multiple trigger phrases - if ANY phrase is found in user's input, show the solution
# Order matters: more specific phrases should come first
solutions = [
    # Outlook / Email issues
    {
        "triggers": ["outlook not syncing", "email not syncing", "mailbox not syncing", "emails not loading", "outlook sync"],
        "steps": [
            "Check your internet connection",
            "Restart Outlook completely (File → Exit, then reopen)",
            "Check mailbox storage limit in Outlook (File → Office Account → Mailbox Settings)",
            "Run Outlook in Safe Mode: Win+R, type 'outlook /safe'",
            "Repair Office: Settings → Apps → Microsoft 365 → Modify → Quick Repair",
            "If still failing, contact IT support for mailbox check"
        ]
    },
    {
        "triggers": ["can't send email", "cannot send email", "email not sending", "outlook won't send", "emails stuck in outbox"],
        "steps": [
            "Check you're connected to the internet",
            "Verify your Outbox - wait a few minutes for stuck emails",
            "Check if you're over the attachment size limit (usually 25MB)",
            "Disable antivirus temporarily to rule out blocking",
            "Run Outlook in Safe Mode: Win+R, type 'outlook /safe'",
            "Create a new Outlook profile: Control Panel → Mail → Show Profiles"
        ]
    },
    {
        "triggers": ["can't open attachment", "attachment won't open", "attachment not opening", "can't download attachment"],
        "steps": [
            "Right-click the attachment and 'Save As' to your desktop, then open from there",
            "Check if the file type is blocked by your organization",
            "Try opening in a different browser or the Outlook desktop app",
            "Scan the file with antivirus - some attachments are blocked for security",
            "Contact the sender to re-send or use a different format (e.g., ZIP)"
        ]
    },
    {
        "triggers": ["calendar not syncing", "calendar not showing", "meetings not showing", "outlook calendar"],
        "steps": [
            "In Outlook, go to File → Account Settings → Account Settings",
            "Select your account and click 'Repair' or 'Change'",
            "Ensure 'Use Cached Exchange Mode' is enabled",
            "Check Calendar view: View → Change View → Calendar",
            "Sync your calendar: Right-click your calendar → Sync"
        ]
    },
    {
        "triggers": ["outlook", "email", "mail"],
        "steps": [
            "Restart Outlook (File → Exit)",
            "Check internet connection",
            "Run Outlook in Safe Mode: Win+R, type 'outlook /safe'",
            "Repair Office: Settings → Apps → Microsoft 365 → Modify → Quick Repair",
            "If issue persists, contact IT support"
        ]
    },
    # Microsoft Teams issues
    {
        "triggers": ["teams can't join meeting", "can't join teams meeting", "teams meeting not working", "unable to join meeting"],
        "steps": [
            "Try joining from the Teams desktop app instead of browser (or vice versa)",
            "Check your camera and microphone permissions in Windows Settings",
            "Disable VPN if connected - it may block Teams",
            "Clear Teams cache: Close Teams, delete %appdata%\\Microsoft\\Teams\\Cache folder",
            "Update Teams: Click your profile picture → Check for updates",
            "Join via phone if urgent: use the dial-in number from the meeting invite"
        ]
    },
    {
        "triggers": ["teams video not working", "camera not working teams", "teams camera", "video not showing"],
        "steps": [
            "Check if another app is using your camera (close Zoom, Skype, etc.)",
            "In Teams meeting: Click ... → Device settings → Verify camera is selected",
            "Test camera in Windows Settings → Privacy → Camera",
            "Restart your computer",
            "Update camera drivers from Device Manager",
            "Try joining from Teams web (teams.microsoft.com) as a workaround"
        ]
    },
    {
        "triggers": ["teams audio not working", "teams no sound", "can't hear teams", "microphone not working teams"],
        "steps": [
            "Click the microphone/speaker icon in the meeting bar to unmute",
            "In Device settings, select correct speaker and microphone",
            "Check Windows volume and ensure Teams isn't muted",
            "Restart Teams completely",
            "Test your devices in Teams: Settings → Devices → Make a test call",
            "Try headphones with built-in mic if laptop mic fails"
        ]
    },
    {
        "triggers": ["teams screen share", "can't share screen teams", "screen share not working"],
        "steps": [
            "Click the Share icon in the meeting toolbar",
            "Choose 'Share desktop' or 'Share window' - avoid sharing 'System audio' if having issues",
            "Ensure no other screen-sharing app is active",
            "Close and rejoin the meeting if share button is grayed out",
            "Update Teams to the latest version"
        ]
    },
    {
        "triggers": ["teams", "microsoft teams"],
        "steps": [
            "Restart the Teams application",
            "Sign out and sign back in",
            "Clear cache: Close Teams, delete %appdata%\\Microsoft\\Teams\\Cache",
            "Check for updates: Profile picture → Check for updates",
            "Try Teams on the web: teams.microsoft.com",
            "Contact IT support if issue persists"
        ]
    },
    # OneDrive issues
    {
        "triggers": ["onedrive not syncing", "onedrive sync", "files not syncing", "onedrive stuck"],
        "steps": [
            "Click the OneDrive cloud icon in system tray → Check sync status",
            "Pause and resume sync: Right-click OneDrive icon → Pause syncing → 2 hours, then resume",
            "Check you have enough disk space",
            "Ensure you're signed in: OneDrive icon → Settings → Account",
            "Reset OneDrive: Win+R, type 'onedrive /reset' (you'll need to sign in again)",
            "Exclude and re-add the folder if a specific folder won't sync"
        ]
    },
    {
        "triggers": ["onedrive", "one drive"],
        "steps": [
            "Check the OneDrive icon in system tray for sync status",
            "Right-click OneDrive → Pause syncing, wait 1 min, then Resume",
            "Sign out and sign back in: OneDrive Settings → Account",
            "Run OneDrive reset: Win+R, type 'onedrive /reset'",
            "Contact IT support for SharePoint/OneDrive admin issues"
        ]
    },
    # Excel issues
    {
        "triggers": ["excel not opening", "excel won't open", "excel crashed", "excel frozen"],
        "steps": [
            "Open Excel in Safe Mode: Win+R, type 'excel /safe'",
            "Disable add-ins: File → Options → Add-ins → Manage Excel Add-ins → Uncheck all",
            "Repair Office: Settings → Apps → Microsoft 365 → Modify → Quick Repair",
            "Restart your computer",
            "If one file fails: Try opening a blank workbook first, then File → Open the file"
        ]
    },
    {
        "triggers": ["excel slow", "excel freezing", "excel performance", "excel lagging"],
        "steps": [
            "Disable automatic calculation: Formulas → Calculation Options → Manual",
            "Close other Excel workbooks and programs",
            "Remove unnecessary formatting and unused rows/columns",
            "Split large files into smaller workbooks",
            "Disable add-ins: File → Options → Add-ins"
        ]
    },
    {
        "triggers": ["excel formula", "formula not working", "excel formula error", "#value", "#ref"],
        "steps": [
            "Check for #REF!, #VALUE!, #NAME? errors - fix the referenced cells",
            "Ensure formula references are correct (no broken links)",
            "Verify number format: cells might be text instead of numbers",
            "Use Evaluate Formula: Formulas → Evaluate Formula to step through",
            "Check for circular references: Formulas → Error Checking"
        ]
    },
    {
        "triggers": ["excel", "spreadsheet"],
        "steps": [
            "Open Excel in Safe Mode: Win+R, type 'excel /safe'",
            "Disable add-ins: File → Options → Add-ins",
            "Run Office repair: Settings → Apps → Microsoft 365 → Modify",
            "Restart your computer"
        ]
    },
    # Word issues
    {
        "triggers": ["word not opening", "word won't open", "word crashed", "word frozen"],
        "steps": [
            "Open Word in Safe Mode: Win+R, type 'winword /safe'",
            "Delete Normal template: Close Word, delete %appdata%\\Microsoft\\Templates\\Normal.dotm",
            "Disable add-ins: File → Options → Add-ins",
            "Repair Office: Settings → Apps → Microsoft 365 → Modify → Quick Repair",
            "Restart your computer"
        ]
    },
    {
        "triggers": ["word", "document"],
        "steps": [
            "Open Word in Safe Mode: Win+R, type 'winword /safe'",
            "Repair Office: Settings → Apps → Microsoft 365 → Modify",
            "Restart your computer"
        ]
    },
    # PowerPoint issues
    {
        "triggers": ["powerpoint not opening", "ppt not opening", "presentation won't open", "powerpoint crashed"],
        "steps": [
            "Open PowerPoint in Safe Mode: Win+R, type 'powerpnt /safe'",
            "Disable add-ins: File → Options → Add-ins",
            "Repair the file: Open PowerPoint → File → Open → Browse → select file → arrow next to Open → Open and Repair",
            "Run Office repair: Settings → Apps → Microsoft 365 → Modify",
            "Try opening on PowerPoint Online (office.com) as workaround"
        ]
    },
    {
        "triggers": ["powerpoint", "presentation", "ppt"],
        "steps": [
            "Open in Safe Mode: Win+R, type 'powerpnt /safe'",
            "Repair Office installation",
            "Try PowerPoint Online at office.com"
        ]
    },
    # Login / Account issues
    {
        "triggers": ["can't login", "cannot login", "can't sign in", "login failed", "sign in failed", "wrong password"],
        "steps": [
            "Verify you're using your work/school email (not personal Microsoft account)",
            "Try signing in at login.microsoftonline.com",
            "Reset your password: Go to passwordreset.microsoftonline.com",
            "Clear browser cache and cookies, or try Incognito/Private mode",
            "Disable VPN if connected",
            "Contact IT support to verify account status and reset if needed"
        ]
    },
    {
        "triggers": ["mfa", "multi-factor", "authenticator", "verification code", "two-factor"],
        "steps": [
            "Ensure you have the Microsoft Authenticator app installed and set up",
            "Use a backup method: backup phone number or alternate email",
            "Request a new code - wait for the 6-digit code to refresh",
            "Check your phone has signal and the Authenticator app is updated",
            "If you lost your phone: Contact IT support immediately to reset MFA"
        ]
    },
    {
        "triggers": ["office activation", "product activated", "license", "office not activated"],
        "steps": [
            "Sign in with your work account: Open any Office app → File → Account → Sign in",
            "Ensure you're connected to the internet",
            "Click 'Update Options' → 'Update Now' to refresh license",
            "Repair Office: Settings → Apps → Microsoft 365 → Modify → Quick Repair",
            "Contact IT to verify your license is assigned in the admin portal"
        ]
    },
    # Network / Connectivity - Company network
    {
        "triggers": ["can't connect to company network", "unable to connect to company network", "company network not working", "corporate network", "office network", "work network"],
        "steps": [
            "Ensure you're in the office or on the correct network (e.g., McKinsey-Secure, not Guest)",
            "Connect to the corporate WiFi using your work credentials (not personal)",
            "For Ethernet: Check the cable is firmly plugged into your laptop and the wall/dock",
            "Restart your network adapter: Settings → Network & Internet → Advanced → More network adapter options → Right-click your adapter → Disable, wait 10 sec, Enable",
            "Run Network Troubleshooter: Settings → Network & Internet → Advanced → Network troubleshooter",
            "If using a docking station: Reseat the dock or try connecting directly to the wall port",
            "Contact IT support - they may need to register your device on the network"
        ]
    },
    {
        "triggers": ["wifi not connecting", "can't connect to wifi", "wifi won't connect", "unable to join wifi", "wireless not working"],
        "steps": [
            "Forget the network and reconnect: Settings → Network & Internet → WiFi → Manage known networks → Select network → Forget, then reconnect with password",
            "Ensure WiFi is turned on (check the WiFi icon in system tray)",
            "Restart your WiFi adapter: Run 'netsh wlan disconnect' then reconnect",
            "Move closer to the router/access point",
            "Check if other devices can connect to the same WiFi",
            "Run Network Troubleshooter: Settings → Network & Internet → Advanced → Network troubleshooter",
            "Update WiFi drivers: Device Manager → Network adapters → Right-click your adapter → Update driver"
        ]
    },
    {
        "triggers": ["ethernet not working", "wired connection", "cable not working", "ethernet cable", "no ethernet"],
        "steps": [
            "Check the cable is firmly connected at both ends (laptop and wall/dock/router)",
            "Try a different Ethernet cable if available",
            "Check for a lit LED on the Ethernet port (indicates link)",
            "Disable and re-enable the adapter: Settings → Network & Internet → Advanced → More network adapter options",
            "Update Ethernet drivers from Device Manager",
            "If using a dock: Try connecting directly to the wall port to rule out dock issues"
        ]
    },
    {
        "triggers": ["slow internet", "internet slow", "connection slow", "slow connection", "lagging"],
        "steps": [
            "Close bandwidth-heavy apps (video calls, large downloads, streaming)",
            "Run a speed test to confirm (e.g., fast.com or speedtest.net)",
            "Restart your router/modem",
            "Connect via Ethernet instead of WiFi for more stable speed",
            "If on VPN: Disconnect and test - VPN can slow connection",
            "Contact IT if office network is consistently slow"
        ]
    },
    {
        "triggers": ["connection drops", "internet keeps dropping", "keeps disconnecting", "connection unstable", "wifi drops"],
        "steps": [
            "Move closer to the WiFi access point",
            "Restart your router and modem",
            "Update your network adapter drivers",
            "Disable power-saving for WiFi: Device Manager → Network adapters → Right-click adapter → Properties → Power Management → Uncheck 'Allow computer to turn off this device'",
            "For WiFi: Change the channel on your router if you have access (less interference)",
            "Contact IT if issue persists - may be access point or network infrastructure"
        ]
    },
    {
        "triggers": ["can't access internal", "internal sites not loading", "intranet not working", "company sites", "internal resources"],
        "steps": [
            "Connect to VPN - many internal resources require VPN when working remotely",
            "Ensure you're on the corporate network (office WiFi or VPN)",
            "Clear browser cache and try again",
            "Try a different browser",
            "Check if the URL is correct (bookmarks can be outdated)",
            "Contact IT - you may need access permissions or the site may be down"
        ]
    },
    {
        "triggers": ["dns", "dns error", "page can't be displayed", "server dns address", "dns lookup"],
        "steps": [
            "Flush DNS: Open Command Prompt as Admin, run 'ipconfig /flushdns'",
            "Restart your router/modem",
            "Try using a different DNS: Settings → Network & Internet → WiFi → your network → Edit → IP assignment → Edit → set DNS to 8.8.8.8 (temporary test)",
            "Disable VPN temporarily to test",
            "Contact IT - corporate DNS may need to be configured"
        ]
    },
    {
        "triggers": ["no internet", "internet not working", "can't connect", "no connection", "network connection", "connectivity"],
        "steps": [
            "Check if other devices have internet (router issue vs device issue)",
            "Restart your router and modem",
            "Run Windows Network Troubleshooter: Settings → Network & Internet → Advanced → Network troubleshooter",
            "For WiFi: Forget the network and reconnect with the password",
            "Check if you need to connect to VPN for work resources",
            "Contact IT support if office network is down"
        ]
    },
    {
        "triggers": ["vpn", "can't connect vpn", "vpn not working", "remote access", "vpn connection"],
        "steps": [
            "Verify your VPN credentials (username/password or certificate)",
            "Check you have internet before connecting to VPN",
            "Restart the VPN client",
            "Try a different network (e.g., mobile hotspot) to rule out network blocking",
            "Update VPN client to latest version",
            "Contact IT support - VPN may need to be reconfigured"
        ]
    },
    {
        "triggers": ["network", "connection", "connectivity"],
        "steps": [
            "Run Windows Network Troubleshooter: Settings → Network & Internet → Advanced → Network troubleshooter",
            "Restart your router/modem and network adapter",
            "For WiFi: Forget and reconnect to the network",
            "For Ethernet: Check cable connections",
            "Ensure VPN is connected if you need to access work resources remotely",
            "Contact IT support for further assistance"
        ]
    },
    # SharePoint
    {
        "triggers": ["sharepoint", "can't access sharepoint", "sharepoint access denied", "sharepoint not loading"],
        "steps": [
            "Verify you're signed in with the correct work account",
            "Check if you have permission - request access from the site owner",
            "Try a different browser or clear cache",
            "Ensure you're on the corporate network or VPN if required",
            "Try the direct link from your email or Teams",
            "Contact IT or the document owner for access"
        ]
    },
    # General
    {
        "triggers": ["printer", "can't print", "printing", "print not working"],
        "steps": [
            "Check if the printer is on and connected to the network",
            "In Windows: Settings → Bluetooth & devices → Printers → Select printer → Print test page",
            "Clear the print queue: Open printer in Settings → Open print queue → Cancel all documents",
            "Reinstall the printer: Remove it and add again",
            "For network printers: Ensure you're on the same network or VPN",
            "Contact IT for printer driver or network printer setup"
        ]
    },
    {
        "triggers": ["keyboard", "mouse", "peripheral", "usb"],
        "steps": [
            "Try a different USB port",
            "Unplug and replug the device",
            "Check in Device Manager for yellow warning icons",
            "Restart your computer",
            "Try the device on another computer to rule out hardware failure",
            "Contact IT for replacement if faulty"
        ]
    },
]


def find_solutions(user_input):
    """Find matching solutions based on user's description. Returns list of steps or empty list."""
    if not user_input or not user_input.strip():
        return []
    
    issue = user_input.lower().strip()
    matched_steps = []
    
    # Sort by longest/most specific triggers first
    for solution in solutions:
        for trigger in solution["triggers"]:
            if trigger in issue:
                matched_steps = solution["steps"]
                break
        if matched_steps:
            break
    
    return matched_steps


@app.route("/", methods=["GET", "POST"])
def home():
    result = []
    no_match = False
    
    if request.method == "POST":
        issue = request.form.get("issue", "").strip()
        result = find_solutions(issue)
        no_match = len(issue) > 0 and len(result) == 0
    
    return render_template("index.html", result=result, no_match=no_match)


if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=True)
