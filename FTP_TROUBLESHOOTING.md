# FTP Connection Troubleshooting Guide

## Quick Test

First, verify the FTP server is running:

```bash
cd rag_system
source myenv/bin/activate
python test_ftp.py
```

If this shows "✅ FTP connection test successful!", the server is working.

## Common Connection Issues

### 1. Passive Mode (Most Common)

FTP uses two modes:
- **Active Mode**: Server connects to client (often blocked by firewalls)
- **Passive Mode**: Client connects to server (recommended)

**Solution**: Configure your FTP client to use **Passive Mode**.

### 2. Client-Specific Configuration

#### FileZilla
1. Site Manager → New Site
2. General tab:
   - Host: `localhost` (or server IP)
   - Port: `2121`
   - Protocol: `FTP - File Transfer Protocol`
   - Encryption: `Use plain FTP (insecure)`
   - Logon Type: `Anonymous`
3. Transfer Settings tab:
   - Transfer mode: `Passive`

#### Cyberduck
1. Open Connection
2. Server: `localhost:2121`
3. Protocol: `FTP (File Transfer Protocol)`
4. Check "Passive Mode" checkbox

#### Command Line
```bash
# Use -p for passive mode
ftp -p localhost 2121

# Or use lftp (better passive mode support)
lftp -u anonymous, ftp://localhost:2121
```

#### Windows Command Prompt
```cmd
ftp -s:localhost 2121
# Then type: passive
```

### 3. Firewall Issues

If connecting from another machine, ensure ports are open:

```bash
# For ufw (Ubuntu/Debian)
sudo ufw allow 2121/tcp
sudo ufw allow 60000:65535/tcp

# For firewalld (CentOS/RHEL)
sudo firewall-cmd --permanent --add-port=2121/tcp
sudo firewall-cmd --permanent --add-port=60000-65535/tcp
sudo firewall-cmd --reload

# For iptables
sudo iptables -A INPUT -p tcp --dport 2121 -j ACCEPT
sudo iptables -A INPUT -p tcp --dport 60000:65535 -j ACCEPT
```

### 4. SELinux (if on CentOS/RHEL)

```bash
# Check if SELinux is blocking
sudo cat /var/log/audit/audit.log | grep ftp

# Temporarily disable SELinux for testing
sudo setenforce 0
```

### 5. Docker/Container Issues

If running in Docker, map ports:
```bash
docker run -p 2121:2121 -p 60000-60100:60000-60100 your-image
```

## Testing Connection

### From localhost:
```bash
python test_ftp.py
```

### From another machine:
```bash
ftp -p YOUR_SERVER_IP 2121
# Username: anonymous
# Password: (any email)
```

## Debug Mode

Enable debug logging in your FTP client:

```python
from ftplib import FTP
ftp = FTP()
ftp.set_debuglevel(2)  # Verbose debug output
ftp.connect('localhost', 2121)
ftp.login('anonymous', 'test@example.com')
```

## Connection Checklist

- [ ] FTP server is running (`python start_ftp_server.py`)
- [ ] Port 2121 is accessible (not blocked by firewall)
- [ ] Using Passive Mode in FTP client
- [ ] Passive port range (60000-65535) is open
- [ ] Correct hostname/IP address
- [ ] No VPN/proxy interfering

## Still Not Working?

Check system logs:
```bash
# Check if server is listening
ss -tlnp | grep 2121

# Check for errors
journalctl -xe | grep ftp

# Test with telnet
telnet localhost 2121
```

## Default Configuration

- **Host**: `0.0.0.0` (all interfaces)
- **Port**: `2121`
- **Username**: `anonymous`
- **Password**: Any email address
- **Passive Ports**: `60000-65535`
- **Upload Directory**: `./ftp_uploads/documents`

## Example Session

```bash
$ ftp -p localhost 2121
Connected to localhost.
220 Welcome to RAG System FTP Server
Name (localhost:user): anonymous
331 Username ok, send password.
Password: user@example.com
230 Login successful.
Remote system type is UNIX.
ftp> ls
200 Active data connection established.
150 Opening ASCII mode data connection for /bin/ls.
-rw-r--r-- 1 user user 1234 Jan 01 12:00 document.pdf
226 Transfer complete.
ftp> put myfile.pdf
local: myfile.pdf remote: myfile.pdf
200 PORT command successful.
150 Opening BINARY mode data connection.
226 Transfer complete.
1234 bytes sent.
ftp> quit
221 Goodbye.
```

## Need Help?

If you're still having issues:
1. Run `python test_ftp.py` and share the output
2. Check your FTP client logs
3. Verify firewall settings
4. Try a different FTP client (lftp is recommended)
