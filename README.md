# OperatorWeb - Must-Gather Analysis Web Application

## Overview
OperatorWeb is an AI-powered web application that automates the analysis of OpenShift must-gather files, specifically focusing on operator upgrade path analysis. It reduces analysis time from 45-60 minutes to 5-8 minutes (90% time reduction).

## Features
- **Automated Must-Gather Analysis**: Upload and analyze must-gather files instantly
- **Operator Upgrade Path Analysis**: Identifies upgrade paths for 59 different OpenShift operators
- **Version Compatibility**: Supports OCP versions 4.14 through 4.21
- **AI-Powered Insights**: Uses Claude AI API for intelligent analysis
- **Upgrade Blocker Detection**: Identifies potential issues before upgrades
- **Version Recommendations**: Suggests optimal upgrade sequences

## Technology Stack
- **Backend**: Python Flask
- **Frontend**: React
- **AI Integration**: Claude AI API (Anthropic)
- **Data Processing**: Python data analysis libraries

## Supported Operators (59 total)
Analyzes upgrade paths for major OpenShift operators including:
- OpenShift Container Platform core operators
- Red Hat OpenShift AI (RHOAI)
- OpenShift Virtualization
- Advanced Cluster Management (RHACM)
- OpenShift Data Foundation (ODF)
- And 54 additional operators

## Supported OCP Versions
- OpenShift 4.14
- OpenShift 4.15
- OpenShift 4.16
- OpenShift 4.17
- OpenShift 4.18
- OpenShift 4.19
- OpenShift 4.20
- OpenShift 4.21

## Installation

### Prerequisites
```bash
- Python 3.9+
- Node.js 16+
- Claude AI API key (Anthropic)
- Access to Red Hat internal network
```

### Backend Setup
```bash
# Clone repository
git clone <GITLAB_URL>
cd operatorweb

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
export CLAUDE_API_KEY="your-api-key"
export FLASK_APP=app.py
export FLASK_ENV=development

# Run Flask server
flask run
```

### Frontend Setup
```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start React development server
npm start
```

## Usage

### Analyzing a Must-Gather File

1. **Upload Must-Gather**:
   ```bash
   # Extract must-gather archive
   tar -xzf must-gather.tar.gz
   ```

2. **Access Web Interface**:
   - Open browser to `http://localhost:5000`
   - Upload extracted must-gather directory

3. **View Analysis Results**:
   - Operator versions detected
   - Upgrade path recommendations
   - Compatibility issues
   - Version-specific blockers

### API Endpoint
```bash
# POST request to analyze must-gather
curl -X POST http://localhost:5000/api/analyze \
  -F "mustgather=@/path/to/must-gather.tar.gz"
```

## Impact Metrics
- **Time Reduction**: 90% (45-60 min → 5-8 min)
- **Operators Supported**: 59 operators
- **OCP Version Coverage**: 8 versions (4.14-4.21)
- **Team Adoption**: Ready for team-wide deployment

## Use Cases
1. **Pre-Upgrade Analysis**: Identify compatibility issues before cluster upgrades
2. **Operator Version Planning**: Determine optimal operator upgrade sequences
3. **Troubleshooting**: Quick analysis of operator states in must-gather files
4. **Documentation**: Generate upgrade path documentation for customers

## Architecture
```
operatorweb/
├── backend/
│   ├── app.py              # Flask application
│   ├── analyzer.py         # Must-gather analysis logic
│   ├── claude_integration.py  # Claude AI API integration
│   ├── operator_matrix.py  # Operator version compatibility matrix
│   └── requirements.txt    # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── services/       # API service layer
│   │   └── App.js         # Main application
│   └── package.json       # Node dependencies
└── README.md
```

## Configuration

### Environment Variables
```bash
CLAUDE_API_KEY=<your-claude-api-key>
FLASK_SECRET_KEY=<random-secret-key>
UPLOAD_FOLDER=/tmp/must-gather-uploads
MAX_UPLOAD_SIZE=5368709120  # 5GB
```

## Team Adoption
- **Current Users**: Personal use (prototype phase)
- **Target Adoption**: All SBR-Shift team members
- **Training Required**: 15-minute walkthrough
- **Documentation**: Complete user guide included

## Future Enhancements
- [ ] Support for additional operators beyond current 59
- [ ] OCP 4.22+ version support
- [ ] Multi-cluster comparison
- [ ] Historical upgrade trend analysis
- [ ] Automated upgrade runbook generation
- [ ] Integration with Red Hat case management

## Troubleshooting

### Common Issues

**Issue**: Claude API rate limiting
```bash
Solution: Implement retry logic with exponential backoff
```

**Issue**: Large must-gather files timeout
```bash
Solution: Increase Flask timeout in config
```

## Contributing
1. Fork the repository
2. Create feature branch: `git checkout -b feature-name`
3. Commit changes: `git commit -am 'Add feature'`
4. Push to branch: `git push origin feature-name`
5. Submit merge request

## Support
- **Author**: Yash Dandge (rhn-support-ydandge)
- **Team**: SBR-Shift
- **Contact**: Internal Slack #sbr-shift channel

## License
Red Hat Internal Use Only

## Changelog

### Version 1.0 (Q2 2026)
- Initial release
- Support for 59 operators
- OCP 4.14-4.21 compatibility
- Flask + React architecture
- Claude AI integration

---

**Created by**: Yash Dandge  
**Team**: Red Hat Global Support Services - SBR-Shift  
**Date**: Q2 2026
