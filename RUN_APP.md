# OperatorWeb - How to Run the App

**🎉 Your React frontend is ready!**

---

## 🚀 **Running Both Frontend and Backend**

You need **TWO terminals** running at the same time.

---

### **Terminal 1: Backend API** (Flask)

```bash
# Navigate to project root
cd /home/ydandge/operatorweb

# Activate virtual environment
source venv/bin/activate

# Run backend
python src/backend/app.py
```

**Expected output:**
```
==================================================
OperatorWeb API Server
==================================================
Frontend: http://localhost:5173
Backend:  http://localhost:5000
==================================================
 * Serving Flask app 'app'
 * Debug mode: on
 * Running on http://0.0.0.0:5000
```

**Backend will run on:** http://localhost:5000

---

### **Terminal 2: Frontend** (React + Vite)

```bash
# Navigate to frontend directory
cd /home/ydandge/operatorweb/frontend

# Run frontend development server
npm run dev
```

**Expected output:**
```
  VITE v6.x.x  ready in xxx ms

  ➜  Local:   http://localhost:5173/
  ➜  Network: use --host to expose
  ➜  press h + enter to show help
```

**Frontend will run on:** http://localhost:5173

---

## 🌐 **Open Your Browser**

1. Open browser
2. Go to: **http://localhost:5173**
3. You should see the **OperatorWeb** home page!

---

## ✨ **What You'll See**

### **Home Page** (http://localhost:5173)
- Beautiful gradient background
- "OperatorWeb" title
- Drag-and-drop file upload zone
- Recent analyses section
- Feature highlights

### **Navigation**
- **Home** - Upload page
- **Dashboard** - Analysis results (click after upload)
- **Dark Mode Toggle** - Top right corner

### **Try it!**
1. Drag a `.tar.gz` file onto the upload zone (or click to browse)
2. File will upload to backend
3. Auto-redirect to dashboard
4. See operator list with beautiful cards

---

## 📊 **Current Features (MVP)**

✅ **Working:**
- Drag-and-drop must-gather upload
- File upload to backend API
- Dashboard with operator display
- Dark mode toggle
- Responsive design
- Beautiful Tailwind CSS styling

⏸️ **Coming Soon (Week 2-3):**
- Real must-gather parsing
- Dependency graph visualization
- Upgrade compatibility check
- Risk scoring

---

## 🐛 **Troubleshooting**

### **Frontend won't start:**
```bash
cd /home/ydandge/operatorweb/frontend
rm -rf node_modules package-lock.json
npm install
npm run dev
```

### **Backend won't start:**
```bash
cd /home/ydandge/operatorweb
source venv/bin/activate
pip install flask flask-cors
python src/backend/app.py
```

### **CORS errors in browser:**
- Make sure both servers are running
- Backend should show `CORS(app)` enabled
- Check browser console for errors

### **Port already in use:**
```bash
# Kill frontend (port 5173)
lsof -ti:5173 | xargs kill -9

# Kill backend (port 5000)
lsof -ti:5000 | xargs kill -9
```

---

## 🛑 **Stopping the Servers**

### **Stop Frontend:**
- Press `Ctrl + C` in Terminal 2

### **Stop Backend:**
- Press `Ctrl + C` in Terminal 1

---

## 📁 **Project Structure**

```
operatorweb/
├── frontend/                # React app
│   ├── src/
│   │   ├── pages/          # Home, Dashboard
│   │   ├── components/     # FileUpload, Navbar, Loading
│   │   └── api/            # API client
│   └── package.json
│
└── src/backend/
    └── app.py              # Flask API
```

---

## 🎨 **Testing the UI**

### **1. Home Page:**
- ✅ Beautiful gradient background
- ✅ File upload drag-and-drop
- ✅ Dark mode toggle works
- ✅ Navigation works

### **2. Upload Flow:**
- ✅ Drag file to upload zone
- ✅ File uploads to backend
- ✅ Success message appears
- ✅ Auto-redirects to dashboard

### **3. Dashboard:**
- ✅ Shows operator list
- ✅ Color-coded status (green = success, red = failed)
- ✅ Stats cards show counts
- ✅ Responsive layout

---

## 🚀 **Next Development Steps**

### **Week 1 Remaining:**
1. ✅ Frontend created
2. ✅ Backend API created
3. ✅ Upload working
4. ⏸️ Real must-gather parser (coming next!)

### **Week 2:**
- Implement must-gather parser
- Extract real operator data
- Build dependency graph visualization
- Add graph to dashboard

### **Week 3:**
- Upgrade compatibility check
- Risk scoring
- Breaking changes detection

---

## 💻 **Quick Start Commands**

Save this for easy copy-paste:

**Terminal 1 (Backend):**
```bash
cd /home/ydandge/operatorweb && source venv/bin/activate && python src/backend/app.py
```

**Terminal 2 (Frontend):**
```bash
cd /home/ydandge/operatorweb/frontend && npm run dev
```

**Then open:** http://localhost:5173

---

## 🎉 **Congratulations!**

Your OperatorWeb UI is now running! You have:

- ✅ Beautiful React frontend
- ✅ Flask backend API
- ✅ File upload working
- ✅ Dashboard displaying data
- ✅ Dark mode support
- ✅ Responsive design

**Time to start implementing the must-gather parser!** 🚀
