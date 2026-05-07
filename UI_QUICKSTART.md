# OperatorWeb - UI Quick Start

**🎨 Building the Web UI - Start Here!**

---

## 🚀 **Choose Your Frontend Framework**

You have **two options** - both are excellent:

### **Option 1: React** (Recommended - More Popular)
- ✅ More job-relevant
- ✅ Huge ecosystem
- ✅ Better for complex UIs
- ⚠️ Slightly steeper learning curve

### **Option 2: Vue** (Simpler - Easier to Learn)
- ✅ Easier to learn
- ✅ Cleaner syntax
- ✅ Great documentation
- ⚠️ Smaller ecosystem

**Which should you choose?**
- **React** if you want to learn industry-standard framework
- **Vue** if you want faster development with simpler syntax

---

## 🏗️ **Setup Instructions**

### **Step 1: Choose Framework and Create Frontend**

#### **Option A: React Setup**

```bash
cd /home/ydandge/operatorweb

# Create React app with Vite (fast!)
npm create vite@latest frontend -- --template react
cd frontend

# Install dependencies
npm install

# Install additional packages
npm install tailwindcss postcss autoprefixer
npm install axios react-router-dom
npm install reactflow  # For dependency graph
npm install recharts   # For charts

# Initialize Tailwind CSS
npx tailwindcss init -p

# Start development server
npm run dev
```

#### **Option B: Vue Setup**

```bash
cd /home/ydandge/operatorweb

# Create Vue app with Vite
npm create vite@latest frontend -- --template vue
cd frontend

# Install dependencies
npm install

# Install additional packages
npm install tailwindcss postcss autoprefixer
npm install axios vue-router
npm install cytoscape  # For dependency graph
npm install chart.js vue-chartjs  # For charts

# Initialize Tailwind CSS
npx tailwindcss init -p

# Start development server
npm run dev
```

---

### **Step 2: Configure Tailwind CSS**

Create/Update `frontend/tailwind.config.js`:

```javascript
/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx,vue}",
  ],
  theme: {
    extend: {},
  },
  plugins: [],
}
```

Update `frontend/src/index.css`:

```css
@tailwind base;
@tailwind components;
@tailwind utilities;
```

---

### **Step 3: Start Backend API**

In a **new terminal**:

```bash
cd /home/ydandge/operatorweb
source venv/bin/activate

# Start Flask backend
python src/backend/app.py
# Backend will run on http://localhost:5000
```

---

### **Step 4: Access Your App**

- **Frontend:** http://localhost:5173 (Vite default)
- **Backend API:** http://localhost:5000

---

## 📁 **Frontend Structure (React Example)**

```
frontend/
├── public/
│   └── vite.svg
├── src/
│   ├── App.jsx              # Main app component
│   ├── main.jsx             # Entry point
│   ├── index.css            # Global styles
│   │
│   ├── pages/               # Page components
│   │   ├── Home.jsx         # Upload page
│   │   ├── Dashboard.jsx    # Analysis results
│   │   ├── UpgradeCheck.jsx # Upgrade planning
│   │   └── NotFound.jsx     # 404 page
│   │
│   ├── components/          # Reusable components
│   │   ├── FileUpload.jsx   # Drag-and-drop upload
│   │   ├── OperatorCard.jsx # Operator display card
│   │   ├── OperatorList.jsx # List of operators
│   │   ├── DependencyGraph.jsx # Graph visualization
│   │   ├── RiskMeter.jsx    # Risk score meter
│   │   ├── UpgradeSequence.jsx # Upgrade timeline
│   │   ├── Navbar.jsx       # Navigation bar
│   │   └── Loading.jsx      # Loading spinner
│   │
│   ├── api/                 # API client
│   │   └── client.js        # Axios API calls
│   │
│   └── utils/               # Utility functions
│       └── helpers.js
│
├── package.json
├── vite.config.js
└── tailwind.config.js
```

---

## 🎨 **First Component: Home Page with Upload**

Create `frontend/src/pages/Home.jsx`:

```jsx
import { useState } from 'react';
import FileUpload from '../components/FileUpload';

function Home() {
  const [uploadedFile, setUploadedFile] = useState(null);

  const handleFileUpload = (file) => {
    setUploadedFile(file);
    console.log('Uploaded:', file.name);
    // TODO: Send to backend API
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 dark:from-gray-900 dark:to-gray-800">
      <div className="container mx-auto px-4 py-16">
        <div className="text-center mb-12">
          <h1 className="text-5xl font-bold text-gray-900 dark:text-white mb-4">
            OperatorWeb
          </h1>
          <p className="text-xl text-gray-600 dark:text-gray-300">
            OpenShift Operator Dependency & Upgrade Impact Analyzer
          </p>
        </div>

        <div className="max-w-2xl mx-auto">
          <FileUpload onFileUpload={handleFileUpload} />
        </div>

        {uploadedFile && (
          <div className="mt-8 text-center">
            <p className="text-green-600 font-semibold">
              ✓ Uploaded: {uploadedFile.name}
            </p>
            <button className="mt-4 px-6 py-3 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700">
              Analyze Must-gather
            </button>
          </div>
        )}
      </div>
    </div>
  );
}

export default Home;
```

Create `frontend/src/components/FileUpload.jsx`:

```jsx
import { useState } from 'react';

function FileUpload({ onFileUpload }) {
  const [dragActive, setDragActive] = useState(false);

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      onFileUpload(e.dataTransfer.files[0]);
    }
  };

  const handleChange = (e) => {
    e.preventDefault();
    if (e.target.files && e.target.files[0]) {
      onFileUpload(e.target.files[0]);
    }
  };

  return (
    <div
      className={`relative border-2 border-dashed rounded-lg p-12 text-center transition-colors ${
        dragActive 
          ? 'border-indigo-500 bg-indigo-50 dark:bg-indigo-900/20' 
          : 'border-gray-300 dark:border-gray-600 hover:border-indigo-400'
      }`}
      onDragEnter={handleDrag}
      onDragLeave={handleDrag}
      onDragOver={handleDrag}
      onDrop={handleDrop}
    >
      <input
        type="file"
        accept=".tar.gz,.tar,.zip"
        onChange={handleChange}
        className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
      />
      
      <div className="space-y-4">
        <div className="text-6xl">📁</div>
        <div>
          <p className="text-lg font-semibold text-gray-700 dark:text-gray-300">
            Drag & Drop Must-gather Archive
          </p>
          <p className="text-sm text-gray-500 dark:text-gray-400 mt-2">
            or click to browse
          </p>
        </div>
        <p className="text-xs text-gray-400">
          Supports: .tar.gz, .tar, .zip
        </p>
      </div>
    </div>
  );
}

export default FileUpload;
```

---

## 🔧 **Backend API Setup**

Create `src/backend/app.py`:

```python
from flask import Flask, request, jsonify
from flask_cors import CORS
import os

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend

UPLOAD_FOLDER = '/tmp/operatorweb-uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route('/')
def home():
    return jsonify({
        "name": "OperatorWeb API",
        "version": "0.1.0-dev",
        "status": "running"
    })

@app.route('/api/upload', methods=['POST'])
def upload_mustgather():
    """Upload must-gather archive"""
    if 'file' not in request.files:
        return jsonify({"error": "No file provided"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400
    
    # Save file
    filepath = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(filepath)
    
    # TODO: Parse must-gather
    
    return jsonify({
        "success": True,
        "filename": file.filename,
        "upload_id": "12345",  # TODO: Generate unique ID
        "message": "File uploaded successfully"
    })

@app.route('/api/operators/<upload_id>', methods=['GET'])
def get_operators(upload_id):
    """Get operators from uploaded must-gather"""
    # TODO: Implement parser
    
    # Mock data for now
    return jsonify({
        "upload_id": upload_id,
        "operators": [
            {
                "name": "openshift-logging",
                "version": "5.5.0",
                "namespace": "openshift-logging",
                "phase": "Succeeded"
            },
            {
                "name": "servicemesh-operator",
                "version": "2.3.0",
                "namespace": "openshift-operators",
                "phase": "Succeeded"
            }
        ]
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
```

---

## 🚀 **Running Both Frontend and Backend**

### **Terminal 1: Backend**
```bash
cd /home/ydandge/operatorweb
source venv/bin/activate
python src/backend/app.py
```

### **Terminal 2: Frontend**
```bash
cd /home/ydandge/operatorweb/frontend
npm run dev
```

### **Open Browser:**
- Go to: http://localhost:5173
- You should see the upload page!

---

## 📝 **Development Workflow**

1. **Start backend** (Terminal 1)
2. **Start frontend** (Terminal 2)
3. **Edit code** in VS Code/editor
4. **Browser auto-reloads** on save (Vite hot reload)
5. **Test features** in browser
6. **Commit changes** to git

---

## 🎯 **Next Steps After Setup**

1. ✅ Setup frontend (React/Vue)
2. ✅ Create upload page
3. ✅ Setup backend API
4. ⏸️ Connect frontend to backend (axios)
5. ⏸️ Implement must-gather parser
6. ⏸️ Display operators in dashboard
7. ⏸️ Build dependency graph visualization

---

## 💡 **Tips**

- **Hot Reload:** Frontend auto-reloads on save
- **Debug:** Use browser DevTools (F12)
- **API Testing:** Use Postman or curl
- **Dark Mode:** Add toggle button later
- **Responsive:** Test on different screen sizes

---

## 🆘 **Common Issues**

### **Port already in use:**
```bash
# Frontend
lsof -ti:5173 | xargs kill -9

# Backend
lsof -ti:5000 | xargs kill -9
```

### **CORS errors:**
- Make sure `flask-cors` is installed
- Check `CORS(app)` in backend

### **npm install fails:**
```bash
rm -rf node_modules package-lock.json
npm install
```

---

**Ready to build the UI? Choose React or Vue and run the setup!** 🎨🚀
