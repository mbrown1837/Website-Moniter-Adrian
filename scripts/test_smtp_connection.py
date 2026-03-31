import socket
import sys

def test_connection(host, port):
    print(f"Testing connection to {host}:{port}...")
    try:
        sock = socket.create_connection((host, port), timeout=10)
        print(f"✅ Successfully connected to {host}:{port}")
        sock.close()
        return True
    except socket.timeout:
        print(f"❌ Connection to {host}:{port} timed out")
        return False
    except socket.gaierror:
        print(f"❌ Could not resolve hostname {host}")
        return False
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return False

if __name__ == "__main__":
    host = "mail.digitalclics.com"
    ports = [465, 587, 25]
    
    print(f"--- SMTP Connectivity Test for {host} ---")
    results = []
    for port in ports:
        success = test_connection(host, port)
        results.append(success)
    
    if any(results):
        print("\n✅ At least one port is open.")
    else:
        print("\n❌ All ports failed. This suggests a firewall or network issue.")
