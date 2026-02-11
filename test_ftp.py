#!/usr/bin/env python3
"""
FTP Server Diagnostic Tool
Helps troubleshoot FTP connection issues
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_ftp_server():
    """Test FTP server configuration"""
    print("=" * 60)
    print("FTP Server Diagnostic Tool")
    print("=" * 60)
    
    # Test 1: Check if pyftpdlib is installed
    print("\n[1/5] Checking pyftpdlib installation...")
    try:
        from pyftpdlib.authorizers import DummyAuthorizer
        from pyftpdlib.handlers import FTPHandler
        from pyftpdlib.servers import FTPServer
        print("✅ pyftpdlib is installed")
    except ImportError as e:
        print(f"❌ pyftpdlib not installed: {e}")
        print("   Run: pip install pyftpdlib")
        return False
    
    # Test 2: Check if port 2121 is available
    print("\n[2/5] Checking port 2121 availability...")
    import socket
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(2)
        result = sock.connect_ex(('localhost', 2121))
        sock.close()
        if result == 0:
            print("✅ Port 2121 is already in use (server may be running)")
        else:
            print(f"ℹ️  Port 2121 is available (result: {result})")
    except Exception as e:
        print(f"⚠️  Could not check port: {e}")
    
    # Test 3: Check passive port range
    print("\n[3/5] Checking passive port range...")
    passive_ports = range(60000, 60010)  # Test first 10 ports
    available_ports = []
    for port in passive_ports:
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            result = sock.connect_ex(('localhost', port))
            sock.close()
            if result != 0:  # Port is not in use, which is good
                available_ports.append(port)
        except:
            pass
    print(f"✅ Passive ports available: {len(available_ports)} ports in range 60000-60009")
    
    # Test 4: Check firewall (if iptables exists)
    print("\n[4/5] Checking firewall rules...")
    import subprocess
    try:
        result = subprocess.run(['sudo', 'iptables', '-L', '-n'], 
                              capture_output=True, text=True, timeout=5)
        if '2121' in result.stdout:
            print("ℹ️  iptables rules found (check if port 2121 is allowed)")
        else:
            print("ℹ️  No specific iptables rules found for port 2121")
    except Exception as e:
        print(f"ℹ️  Could not check iptables (may require sudo): {e}")
    
    # Test 5: Test basic FTP connection
    print("\n[5/5] Testing basic FTP connection...")
    try:
        from ftplib import FTP
        ftp = FTP()
        ftp.set_debuglevel(2)  # Verbose output
        print("   Connecting to localhost:2121...")
        ftp.connect('localhost', 2121, timeout=5)
        print("   Connected! Logging in as anonymous...")
        ftp.login('anonymous', 'test@example.com')
        print("   Logged in!")
        print("   Current directory:", ftp.pwd())
        ftp.quit()
        print("✅ FTP connection test successful!")
        return True
    except Exception as e:
        print(f"❌ FTP connection test failed: {e}")
        print("\n   Troubleshooting tips:")
        print("   1. Make sure the FTP server is running: python start_ftp_server.py")
        print("   2. Check if port 2121 is blocked by firewall")
        print("   3. Try using passive mode in your FTP client")
        print("   4. Check if SELinux is blocking the connection (if on Linux)")
        return False
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    success = test_ftp_server()
    sys.exit(0 if success else 1)
