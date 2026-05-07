# OperatorWeb - Easy Start Guide

**The simplest way to run OperatorWeb!**

---

## 🚀 **One-Command Start**

```bash
cd /home/ydandge/operatorweb
./start.sh
```

That's it! This single command will:
- ✅ Start the backend API (Flask)
- ✅ Start the frontend (React)
- ✅ Open both on correct ports

**Then open:** http://localhost:5173

---

## 🛑 **Stop the App**

**Option 1: In the terminal where you ran `./start.sh`**
- Press `Ctrl + C`

**Option 2: Use the stop script**
```bash
./stop.sh
```

---

## 📋 **When Do You Need to Run It?**

### **Every Time:**
- ✅ You restart your computer
- ✅ You close the terminal
- ✅ You stop the servers (Ctrl+C)

### **You DON'T Need to Run It:**
- ❌ Already running and working
- ❌ Just editing code (hot reload works automatically)

---

## 🔄 **Daily Workflow**

### **Morning (Start Work):**
```bash
cd /home/ydandge/operatorweb
./start.sh
```

### **Work on Code:**
- Edit files in VS Code or your editor
- Changes auto-reload in browser
- No need to restart!

### **Evening (Stop Work):**
- Press `Ctrl + C` in terminal
- OR run `./stop.sh`

---

## 💡 **Tips**

### **Keep Terminal Open:**
- Leave the terminal running while you work
- You'll see logs from both frontend and backend
- Useful for debugging

### **Multiple Terminals (Alternative):**
If you prefer separate terminals:

**Terminal 1:**
```bash
cd /home/ydandge/operatorweb
source venv/bin/activate
python src/backend/app.py
```

**Terminal 2:**
```bash
cd /home/ydandge/operatorweb/frontend
npm run dev
```

---

## 🐛 **Troubleshooting**

### **"Port already in use" error:**
```bash
./stop.sh
./start.sh
```

### **Backend won't start:**
```bash
source venv/bin/activate
pip install flask flask-cors
./start.sh
```

### **Frontend won't start:**
```bash
cd frontend
npm install
cd ..
./start.sh
```

---

## 🎯 **Quick Reference**

| Command | What it Does |
|---------|--------------|
| `./start.sh` | Start both servers |
| `./stop.sh` | Stop both servers |
| `Ctrl + C` | Stop servers (when running) |

---

## 📊 **What Runs on What Port**

- **Frontend:** http://localhost:5173 (React)
- **Backend:** http://localhost:5000 (Flask API)

**Always open the frontend URL in your browser!**

---

## ✨ **Auto-Reload Features**

### **Frontend (React):**
- ✅ Auto-reloads on file save
- ✅ Hot module replacement (HMR)
- ✅ See changes instantly

### **Backend (Flask):**
- ✅ Auto-reloads on file save (debug mode)
- ✅ No need to restart manually

**Just save your files and see the changes!**

---

## 🚀 **Example Session**

```bash
$ cd /home/ydandge/operatorweb
$ ./start.sh

================================
Starting OperatorWeb
================================

Starting Backend API...
Starting Frontend...

================================
✓ OperatorWeb is running!
================================

Frontend: http://localhost:5173
Backend:  http://localhost:5000

Press Ctrl+C to stop both servers
================================

# Leave this running...
# Open browser to http://localhost:5173
# Edit code in another window
# Press Ctrl+C when done
```

---

**Now it's just ONE command to start everything!** 🎉
