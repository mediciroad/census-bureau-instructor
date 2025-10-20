# Census Data Query Assistant - Monitoring Guide 🔍

Complete guide for monitoring the application in real-time.

---

## 🚀 Quick Start - Enable Logging

### **Restart Server with Logging**
```bash
cd /home/runner/workspace

# Stop current server
pkill -f streamlit

# Start with logging enabled
streamlit run streamlit_app_enhanced.py \
  --server.port 8501 \
  --server.address 0.0.0.0 \
  --server.headless true \
  > streamlit.log 2>&1 &
```

This captures all output (stdout + stderr) to `streamlit.log`.

---

## 🔍 Monitoring Methods

### **Method 1: Monitor Errors Only (Recommended)**

Watch for errors, exceptions, warnings in real-time:

```bash
./monitor_errors.sh
```

Or manually:
```bash
tail -f streamlit.log | grep -iE "error|exception|traceback|warning"
```

**What you'll see:**
- ❌ Errors
- ⚠️  Warnings  
- 🔴 Exceptions
- 📊 Tracebacks

---

### **Method 2: Monitor All Logs**

Watch everything happening in the application:

```bash
./monitor_all.sh
```

Or manually:
```bash
tail -f streamlit.log
```

**What you'll see:**
- All Streamlit events
- User connections
- API calls
- Data processing
- Errors and warnings

---

### **Method 3: View Last N Lines**

See recent activity without continuous monitoring:

```bash
# Last 50 lines
tail -50 streamlit.log

# Last 100 lines
tail -100 streamlit.log

# Search for specific errors
tail -200 streamlit.log | grep -i "error"
```

---

### **Method 4: Search Logs**

Find specific issues or patterns:

```bash
# Find import errors
grep -i "import" streamlit.log

# Find module errors
grep -i "module" streamlit.log

# Find API errors
grep -i "api" streamlit.log

# Find with context (5 lines before/after)
grep -C 5 -i "error" streamlit.log
```

---

### **Method 5: Real-Time Error Count**

Track error frequency:

```bash
# Count errors in real-time
tail -f streamlit.log | grep -i "error" | wc -l

# Count with timestamps
tail -f streamlit.log | grep -i "error" | while read line; do
  echo "[$(date)] $line"
done
```

---

### **Method 6: Browser Console (Client-Side Errors)**

For frontend JavaScript errors:

1. Open the application in browser: `http://localhost:8501`
2. Press `F12` or right-click → Inspect
3. Go to **Console** tab
4. Watch for red error messages

**Common client-side errors:**
- Network errors (failed API calls)
- JavaScript exceptions
- WebSocket disconnections
- Resource loading failures

---

### **Method 7: Health Check Monitoring**

Continuously check if server is healthy:

```bash
# One-time check
curl -s http://localhost:8501/_stcore/health

# Continuous monitoring (every 5 seconds)
watch -n 5 'curl -s http://localhost:8501/_stcore/health'
```

Expected output: `ok`

If empty or error → server is down

---

## 📊 Log File Management

### **Location**
```
/home/runner/workspace/streamlit.log
```

### **View File Size**
```bash
ls -lh streamlit.log
```

### **Clear Old Logs**
```bash
# Clear log file (keep monitoring)
> streamlit.log

# Or delete and recreate
rm streamlit.log
# Server will create new file automatically
```

### **Rotate Logs**
```bash
# Save old logs with timestamp
mv streamlit.log streamlit_$(date +%Y%m%d_%H%M%S).log

# Server will create new streamlit.log
```

---

## 🎯 Common Error Patterns to Watch For

### **Import Errors**
```
ModuleNotFoundError: No module named 'X'
ImportError: cannot import name 'X'
```

**Solution:** Check Python path and installed packages

### **API Errors**
```
HTTP 400/401/403/404/500
Connection refused
Timeout
```

**Solution:** Check Census API availability, internet connection

### **Configuration Errors**
```
KeyError: 'GEMINI_API_KEY'
ValueError: Invalid configuration
```

**Solution:** Check .env file and environment variables

### **Memory Errors**
```
MemoryError
Out of memory
```

**Solution:** Reduce dataset size, restart server

### **Port Errors**
```
Port 8501 is already in use
```

**Solution:** `pkill -f streamlit` then restart

---

## 🔔 Monitoring Scripts

### **monitor_errors.sh**
Watches for errors only
```bash
chmod +x monitor_errors.sh
./monitor_errors.sh
```

### **monitor_all.sh**
Watches all logs
```bash
chmod +x monitor_all.sh
./monitor_all.sh
```

---

## 📈 Advanced Monitoring

### **Log Analysis**
```bash
# Most common errors
grep -i "error" streamlit.log | sort | uniq -c | sort -rn | head -10

# Error timeline
grep -i "error" streamlit.log | cut -d' ' -f1-2

# Unique error types
grep -o "Error: .*" streamlit.log | sort -u
```

### **Performance Monitoring**
```bash
# Watch memory usage
ps aux | grep streamlit | grep -v grep | awk '{print $4, $11}'

# Watch CPU usage
top -b -n 1 | grep streamlit
```

### **Request Monitoring**
```bash
# Count requests
grep -i "GET\|POST" streamlit.log | wc -l

# Watch requests in real-time
tail -f streamlit.log | grep -i "GET\|POST"
```

---

## 🎨 Colored Output

Make errors easier to spot:

```bash
# Install ccze (if available)
tail -f streamlit.log | ccze -A

# Or use grep with color
tail -f streamlit.log | grep --color=always -iE "error|warning|$"
```

---

## 💡 Pro Tips

1. **Keep two terminals open:**
   - Terminal 1: Run the application
   - Terminal 2: Monitor logs

2. **Use tmux or screen:**
   ```bash
   # Start session
   tmux new -s census
   
   # Split window
   Ctrl+B then %
   
   # Left: Run app, Right: Monitor logs
   ```

3. **Create aliases:**
   ```bash
   # Add to ~/.bashrc
   alias watch-errors='tail -f ~/workspace/streamlit.log | grep -i error'
   alias watch-logs='tail -f ~/workspace/streamlit.log'
   ```

4. **Set up log rotation:**
   Prevents log files from growing too large

5. **Monitor network calls:**
   Use browser DevTools → Network tab to see Census API calls

---

## 🚨 Troubleshooting

### **Log file not updating**
```bash
# Check if server is running
ps aux | grep streamlit

# Restart with logging
pkill -f streamlit
streamlit run streamlit_app_enhanced.py > streamlit.log 2>&1 &
```

### **Too many logs**
```bash
# Filter out noise
tail -f streamlit.log | grep -v "GET /_stcore"
```

### **Can't find specific error**
```bash
# Search entire log history
grep -rn "error message" streamlit.log
```

---

## 📝 Example Monitoring Session

```bash
# Terminal 1: Start server with logging
cd /home/runner/workspace
pkill -f streamlit
streamlit run streamlit_app_enhanced.py --server.port 8501 > streamlit.log 2>&1 &

# Terminal 2: Monitor errors
./monitor_errors.sh

# Terminal 3: Check health periodically
watch -n 10 'curl -s http://localhost:8501/_stcore/health'
```

---

## ✅ What to Monitor For

- ✅ **Startup**: "You can now view your Streamlit app"
- ❌ **Import Errors**: ModuleNotFoundError, ImportError
- ❌ **API Errors**: HTTP errors, timeouts
- ⚠️  **Warnings**: Deprecation warnings, config warnings
- 📊 **Usage**: User connections, queries processed
- 💾 **Resources**: Memory usage, response times

---

**Happy Monitoring!** 🔍✨

For questions or issues, check the application logs first!
