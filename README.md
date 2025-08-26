# 📚 RAG Q&A System with LangChain & Gemini

A powerful **Retrieval-Augmented Generation (RAG)** question-answering system built with Streamlit, LangChain, and Google's Gemini AI. Upload your documents and get intelligent answers backed by your own content.

## 🌟 Features

- **Multi-format Document Support**: PDF, Word (.docx/.doc), Excel (.xlsx), and CSV files
- **Advanced RAG Pipeline**: Combines document retrieval with generative AI for accurate answers
- **Google Gemini Integration**: Powered by Gemini 2.5 Flash for high-quality responses
- **Vector Database**: ChromaDB for efficient document embeddings and retrieval
- **Interactive Web Interface**: Clean and intuitive Streamlit UI
- **Source Attribution**: See exactly which documents were used to generate answers
- **Rate Limit Awareness**: Built-in handling for API rate limits

## 🚀 Quick Start

### 1. Prerequisites

- Python 3.8 or higher
- Google Gemini API key ([Get it here](https://makersuite.google.com/app/apikey))

### 2. Installation

Clone the repository and install dependencies:

```bash
git clone <your-repository-url>
cd <your-repository-name>
```

Create and activate virtual environment (recommended):

```bash
# Using venv
python -m venv .alex
source .alex/bin/activate  # On Windows: .alex\Scripts\activate

# Or using conda
conda create -n alex python=3.9
conda activate alex
```

Install required packages:

```bash
pip install -r requirements.txt
```

### 3. Running the Application

```bash
streamlit run streamlit_app.py
```

The application will open in your browser at `http://localhost:8501`

## 🛠️ Configuration

### Environment Variables

You can set your Google API key as an environment variable:

```bash
export GOOGLE_API_KEY="your-api-key-here"
```

Or enter it directly in the application sidebar.

### Supported File Formats

| Format | Extensions | Description |
|--------|------------|-------------|
| PDF | `.pdf` | Standard PDF documents |
| Word | `.docx`, `.doc` | Microsoft Word documents |
| Excel | `.xlsx` | Microsoft Excel spreadsheets |
| CSV | `.csv` | Comma-separated values |

## 📁 Project Structure

```
├── streamlit_app.py      # Main application file
├── requirements.txt      # Python dependencies
├── railway.json         # Railway deployment configuration
├── README.md           # This file
└── .alex/             # Virtual environment (optional)
```

## 🔧 Key Components

### Document Processing Pipeline

1. **File Upload**: Multi-format document upload with validation
2. **Text Extraction**: Specialized loaders for each file type
3. **Chunking**: Documents split into manageable pieces
4. **Embedding**: Text converted to vectors using Google's embedding model
5. **Storage**: Vectors stored in ChromaDB for fast retrieval

### RAG Chain

1. **Query Processing**: User question analysis and preprocessing
2. **Retrieval**: Relevant document chunks retrieved using similarity search
3. **Context Assembly**: Retrieved chunks combined as context
4. **Generation**: Gemini AI generates answer based on context
5. **Source Attribution**: Original sources displayed for transparency

## 🌐 Deployment

### Railway Deployment

This project is configured for easy deployment on Railway:

```bash
railway login
railway link
railway up
```

The `railway.json` configuration handles:
- Nixpacks build system
- Automatic dependency installation
- Streamlit server startup
- Health checks and restart policies

### Other Platforms

The application can be deployed on any platform supporting Python web applications:

- **Streamlit Cloud**: Direct deployment from GitHub
- **Heroku**: Using the included `requirements.txt`
- **Docker**: Container-ready application structure

## 📊 API Rate Limits

Google Gemini Free Tier limitations:
- **Gemini 2.5 Flash**: 15 requests/minute
- **Text Embeddings**: 100 requests/minute

The application includes built-in rate limit handling and user notifications.

## 🔒 Security Features

- **API Key Protection**: Secure input with password masking
- **Temporary File Handling**: Automatic cleanup of uploaded files
- **Environment Variable Support**: Secure key storage options
- **Input Validation**: File type and size validation

## 🐛 Troubleshooting

### Common Issues

1. **API Key Errors**
   - Ensure your Google API key is valid
   - Check if Gemini API is enabled in your Google Cloud project

2. **Document Processing Failures**
   - Verify file format is supported
   - Check file size limitations
   - Ensure files are not password-protected

3. **Memory Issues**
   - Large files may require more RAM
   - Consider processing files in smaller batches

### Error Logs

The application provides detailed error messages in the UI. For debugging:

```bash
streamlit run streamlit_app.py --logger.level=debug
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes and commit: `git commit -m 'Add feature'`
4. Push to the branch: `git push origin feature-name`
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **LangChain**: Framework for building LLM applications
- **Google Gemini**: Powerful generative AI capabilities
- **Streamlit**: Beautiful and fast web app framework
- **ChromaDB**: Efficient vector database for embeddings

## 📞 Support

For questions, issues, or contributions:

- Create an issue on GitHub
- Check the documentation for detailed guides
- Review rate limits and API usage guidelines

---

**Built with ❤️ using LangChain, Streamlit, and Google Gemini**
