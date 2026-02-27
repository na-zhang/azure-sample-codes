# Azure Speech Service Connection Issues - Troubleshooting Guide

## Problem Summary

Both WebSocket (SDK) and HTTPS REST API connections to Azure Speech Service are failing with SSL/TLS errors:

### SDK Error (WebSocket):
```
Connection failed (no connection to the remote host). Internal error: 11.
Error details: Failed with error: WS_OPEN_ERROR_UNDERLYING_IO_ERROR
wss://westus2.stt.speech.microsoft.com/stt/speech/universal/v2
```

### REST API Error (HTTPS):
```
SSLError(SSLEOFError(8, 'EOF occurred in violation of protocol (_ssl.c:2406)'))
HTTPSConnectionPool(host='westus2.stt.speech.microsoft.com', port=443)
```

## Root Cause

This is a **network-level SSL/TLS connection issue**, not a code problem. The Azure Speech Service endpoints are being blocked or interfered with by network infrastructure.

## Common Causes in WSL2 Environment

1. **Corporate Firewall/Proxy**
   - Blocks WebSocket connections (wss://)
   - Performs SSL inspection/interception
   - Blocks certain Azure domains

2. **WSL2 Network Configuration**
   - NAT/bridging issues
   - DNS resolution problems
   - MTU size mismatches

3. **SSL/TLS Certificate Issues**
   - Missing root certificates
   - Corporate SSL interception
   - Outdated CA bundle

4. **Antivirus/Security Software**
   - Blocks certain ports
   - Inspects SSL traffic
   - Filters WebSocket connections

## Diagnostic Steps

### 1. Test Basic Connectivity

```bash
# Test DNS resolution
nslookup westus2.stt.speech.microsoft.com

# Test HTTPS connectivity
curl -v https://westus2.stt.speech.microsoft.com

# Test WebSocket (if wscat is installed)
wscat -c wss://westus2.stt.speech.microsoft.com
```

### 2. Check SSL/TLS

```bash
# Test SSL handshake
openssl s_client -connect westus2.stt.speech.microsoft.com:443 -servername westus2.stt.speech.microsoft.com

# Check certificate chain
curl -v https://westus2.stt.speech.microsoft.com 2>&1 | grep -A 10 "SSL connection"
```

### 3. Check Proxy Settings

```bash
# Check environment proxy variables
echo $HTTP_PROXY
echo $HTTPS_PROXY
echo $http_proxy
echo $https_proxy

# Check system proxy
cat /etc/environment
```

### 4. Check Firewall

```bash
# Check if firewall is active
sudo iptables -L
sudo ufw status

# Test if port 443 is accessible
nc -zv westus2.stt.speech.microsoft.com 443
telnet westus2.stt.speech.microsoft.com 443
```

## Workaround Solutions

### Option 1: Test from Different Network

The simplest test is to try from a different network:
- Mobile hotspot
- Home WiFi (not corporate)
- Different WSL distribution
- Native Windows (not WSL)

### Option 2: Use Windows Native Python

Run the scripts from Windows Command Prompt/PowerShell instead of WSL:

```powershell
# Install Python on Windows
# Install dependencies: pip install azure-cognitiveservices-speech python-dotenv

# Convert paths
python pronunciation_assessment_rest.py "C:\path\to\audio.wav" "reference text"
```

### Option 3: Configure Proxy (if applicable)

If behind corporate proxy:

```bash
# Set proxy environment variables
export HTTP_PROXY=http://proxy.company.com:8080
export HTTPS_PROXY=http://proxy.company.com:8080
export NO_PROXY=localhost,127.0.0.1

# For Python requests library, also set
export REQUESTS_CA_BUNDLE=/etc/ssl/certs/ca-certificates.crt
```

### Option 4: Use Azure Speech Service from Azure VM

Create an Azure VM in the same region and run the assessment from there:
- No network restrictions
- Low latency to Speech Service
- Consistent environment

### Option 5: Use Azure Batch API (Alternative Approach)

For batch processing, use the Batch Transcription API which works differently:

```python
# Uses different endpoints that might not be blocked
# See: https://learn.microsoft.com/azure/ai-services/speech-service/batch-transcription
```

## WSL2-Specific Fixes

### Fix 1: Update WSL2 Network Settings

Create or edit `/etc/wsl.conf`:

```ini
[network]
generateResolvConf = false
```

Then create `/etc/resolv.conf`:

```
nameserver 8.8.8.8
nameserver 8.8.4.4
```

Restart WSL:
```powershell
wsl --shutdown
```

### Fix 2: Update CA Certificates

```bash
sudo apt-get update
sudo apt-get install --reinstall ca-certificates
sudo update-ca-certificates
```

### Fix 3: Use Windows DNS

In PowerShell (as Administrator):
```powershell
wsl --shutdown
# Edit .wslconfig in %USERPROFILE%
```

Add to `%USERPROFILE%\.wslconfig`:
```ini
[wsl2]
dnsTunneling=true
```

## Verification Tests

### Test 1: Basic HTTPS Connectivity

```bash
python3 -c "
import requests
response = requests.get('https://westus2.api.cognitive.microsoft.com', timeout=10)
print(f'Status: {response.status_code}')
"
```

### Test 2: Speech Service Health

```bash
curl -v -H "Ocp-Apim-Subscription-Key: YOUR_KEY" \
  "https://westus2.stt.speech.microsoft.com/speech/recognition/conversation/cognitiveservices/v1?language=en-US"
```

### Test 3: WebSocket Connectivity

```bash
# Install wscat if needed: npm install -g wscat
wscat -c "wss://westus2.stt.speech.microsoft.com/stt/speech/universal/v2"
```

## Alternative Services (If Azure Speech is Blocked)

If your network blocks Azure Speech Service entirely:

1. **Google Cloud Speech-to-Text**
   - Different endpoints might not be blocked
   - Similar pronunciation assessment features

2. **OpenAI Whisper (Local)**
   - Runs completely offline
   - No network required
   - Can be combined with phoneme analysis tools

3. **Mozilla DeepSpeech**
   - Open-source, runs locally
   - No cloud dependencies

## Recommended Next Steps

1. **Immediate**: Try from a mobile hotspot to verify it's a network issue
2. **Short-term**: Contact IT department to allow Azure Speech Service domains
3. **Long-term**: Set up Azure VM for consistent access

## Required Firewall Rules for IT Department

Request IT to allow these domains/URLs:

```
Hostnames:
- *.stt.speech.microsoft.com
- *.api.cognitive.microsoft.com
- *.speech.microsoft.com

Protocols:
- HTTPS (TCP 443)
- WebSocket Secure (WSS on TCP 443)

Specific for westus2:
- westus2.stt.speech.microsoft.com
- westus2.api.cognitive.microsoft.com
```

## Contact Information

- Azure Support: https://azure.microsoft.com/support/
- Azure Speech Service Status: https://status.azure.com/
- WSL Issues: https://github.com/microsoft/WSL/issues

## Verification Script

Created `test_connection.py` to diagnose connection issues:

```bash
python3 test_connection.py
```

This will test:
- Config creation
- Basic connectivity
- Speech recognition
- SSL/TLS handshake

## Summary

Your issue is **network-level SSL/TLS blocking**, not a code issue. The scripts are correct, but Azure Speech Service endpoints are unreachable from your current network environment.

**Quickest solution**: Test from a mobile hotspot or different network to verify functionality.
