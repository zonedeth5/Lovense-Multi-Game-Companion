# Lovense LAN GUI POC

Windows: double-click `Launch-POC.vbs`. It suppresses the PowerShell console and opens one visible GUI. Closing the GUI exits the process. No service, scheduled task, polling loop, LAN scan, cloud API, remote server, game inspection, or automatic activation.

Enter the exact LAN IP/hostname and HTTPS port shown by Lovense Remote. **Get Toys** sends a user-triggered `GetToys` request. **Emergency Stop** sends the documented Stop command only after a separate confirmation. The documented Stop example omits a toy ID and may apply broadly to connected toys.

TLS validation remains enabled using Windows/.NET defaults. If the certificate does not validate for the entered IP/hostname, the request fails closed. Do not disable certificate verification. HTTP response is not physical verification; observe the toy directly.

Requirements: Windows 10/11, Windows PowerShell 5.1+, .NET Framework HttpClient. Official API: https://developer.lovense.com/docs/standard-solutions/standard-api
