import React, { useState, useEffect } from 'react';
import './App.css';
import axios from 'axios';
import { Button } from './components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './components/ui/card';
import { Badge } from './components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './components/ui/tabs';
import { Alert, AlertDescription } from './components/ui/alert';
import { Progress } from './components/ui/progress';
import { Textarea } from './components/ui/textarea';
import { Input } from './components/ui/input';
import { useDropzone } from 'react-dropzone';
import { 
  Upload, 
  FileText, 
  Brain, 
  Shield, 
  Search, 
  AlertTriangle, 
  CheckCircle,
  Clock,
  TrendingUp,
  Eye,
  Download,
  Zap
} from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

function App() {
  const [documents, setDocuments] = useState([]);
  const [selectedDocument, setSelectedDocument] = useState(null);
  const [queries, setQueries] = useState([]);
  const [currentQuery, setCurrentQuery] = useState('');
  const [loading, setLoading] = useState(false);
  const [metrics, setMetrics] = useState(null);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [activeTab, setActiveTab] = useState('upload');

  useEffect(() => {
    fetchDocuments();
    fetchMetrics();
  }, []);

  const fetchDocuments = async () => {
    try {
      const response = await axios.get(`${API}/documents`);
      setDocuments(response.data);
    } catch (error) {
      console.error('Error fetching documents:', error);
    }
  };

  const fetchMetrics = async () => {
    try {
      const response = await axios.get(`${API}/audit/metrics`);
      setMetrics(response.data);
    } catch (error) {
      console.error('Error fetching metrics:', error);
    }
  };

  const fetchDocumentQueries = async (documentId) => {
    try {
      const response = await axios.get(`${API}/documents/${documentId}/queries`);
      setQueries(response.data);
    } catch (error) {
      console.error('Error fetching queries:', error);
    }
  };

  const onDrop = async (acceptedFiles) => {
    const file = acceptedFiles[0];
    if (!file) return;

    setLoading(true);
    setUploadProgress(10);
    
    const formData = new FormData();
    formData.append('file', file);

    try {
      setUploadProgress(50);
      const response = await axios.post(`${API}/documents/upload`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });
      
      setUploadProgress(100);
      setTimeout(() => {
        setUploadProgress(0);
        setLoading(false);
      }, 1000);
      
      fetchDocuments();
      fetchMetrics();
      setActiveTab('library');
    } catch (error) {
      console.error('Upload error:', error);
      setLoading(false);
      setUploadProgress(0);
    }
  };

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf']
    },
    multiple: false
  });

  const handleQuery = async () => {
    if (!selectedDocument || !currentQuery.trim()) return;

    setLoading(true);
    try {
      const response = await axios.post(`${API}/documents/${selectedDocument.id}/query`, {
        document_id: selectedDocument.id,
        question: currentQuery
      });
      
      await fetchDocumentQueries(selectedDocument.id);
      setCurrentQuery('');
      fetchMetrics();
    } catch (error) {
      console.error('Query error:', error);
    }
    setLoading(false);
  };

  const selectDocument = (doc) => {
    setSelectedDocument(doc);
    fetchDocumentQueries(doc.id);
    setActiveTab('query');
  };

  const getConfidenceColor = (score) => {
    if (score >= 0.8) return 'text-green-600';
    if (score >= 0.6) return 'text-yellow-600'; 
    return 'text-red-600';
  };

  const getRiskBadgeVariant = (risk) => {
    switch (risk) {
      case 'low': return 'default';
      case 'medium': return 'secondary';
      case 'high': return 'destructive';
      default: return 'default';
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-100">
      {/* Hero Section */}
      <div className="relative overflow-hidden bg-gradient-to-r from-slate-900 via-blue-900 to-indigo-900">
        <div className="absolute inset-0 bg-black/20"></div>
        <div 
          className="absolute inset-0 opacity-30"
          style={{
            backgroundImage: `url('https://images.unsplash.com/photo-1454165804606-c3d57bc86b40?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NDQ2NDN8MHwxfHNlYXJjaHwxfHxzY2llbnRpZmljJTIwcmVzZWFyY2h8ZW58MHx8fHwxNzU3NTAwOTI5fDA&ixlib=rb-4.1.0&q=85')`,
            backgroundSize: 'cover',
            backgroundPosition: 'center'
          }}
        ></div>
        <div className="relative max-w-7xl mx-auto px-4 py-24 sm:px-6 lg:px-8">
          <div className="text-center">
            <div className="flex justify-center mb-6">
              <div className="p-3 bg-white/10 backdrop-blur-md rounded-full">
                <Brain className="h-12 w-12 text-blue-300" />
              </div>
            </div>
            <h1 className="text-5xl md:text-6xl font-bold text-white mb-6">
              AI Research Assistant
            </h1>
            <p className="text-xl md:text-2xl text-blue-100 mb-8 max-w-3xl mx-auto">
              Upload scientific documents, get intelligent summaries, and query with natural language. 
              Built with responsible AI safeguards.
            </p>
            <div className="flex flex-wrap justify-center gap-6 text-sm text-blue-200">
              <div className="flex items-center gap-2">
                <Shield className="h-4 w-4" />
                Hallucination Detection
              </div>
              <div className="flex items-center gap-2">
                <TrendingUp className="h-4 w-4" />
                Confidence Scoring
              </div>
              <div className="flex items-center gap-2">
                <Eye className="h-4 w-4" />
                Audit Logging
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-4 py-12 sm:px-6 lg:px-8">
        <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
          <TabsList className="grid w-full grid-cols-4 mb-8">
            <TabsTrigger value="upload" className="flex items-center gap-2">
              <Upload className="h-4 w-4" />
              Upload
            </TabsTrigger>
            <TabsTrigger value="library" className="flex items-center gap-2">
              <FileText className="h-4 w-4" />
              Library
            </TabsTrigger>
            <TabsTrigger value="query" className="flex items-center gap-2">
              <Search className="h-4 w-4" />
              Query
            </TabsTrigger>
            <TabsTrigger value="metrics" className="flex items-center gap-2">
              <Shield className="h-4 w-4" />
              AI Safety
            </TabsTrigger>
          </TabsList>

          {/* Upload Tab */}
          <TabsContent value="upload" className="space-y-6">
            <Card className="border-2 border-dashed border-blue-300 bg-gradient-to-br from-white to-blue-50">
              <CardHeader className="text-center">
                <CardTitle className="flex items-center justify-center gap-2 text-2xl">
                  <Upload className="h-6 w-6" />
                  Upload Scientific Document
                </CardTitle>
                <CardDescription>
                  Upload PDF documents to analyze with AI. Supports research papers, reports, and academic texts.
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div
                  {...getRootProps()}
                  className={`p-12 border-2 border-dashed rounded-lg text-center cursor-pointer transition-all duration-300 ${
                    isDragActive 
                      ? 'border-blue-500 bg-blue-50 scale-105' 
                      : 'border-gray-300 hover:border-blue-400 hover:bg-gray-50'
                  }`}
                >
                  <input {...getInputProps()} />
                  <div className="space-y-4">
                    <div className="mx-auto w-16 h-16 bg-blue-100 rounded-full flex items-center justify-center">
                      <FileText className="h-8 w-8 text-blue-600" />
                    </div>
                    {isDragActive ? (
                      <p className="text-lg font-medium text-blue-600">Drop your PDF here...</p>
                    ) : (
                      <>
                        <p className="text-lg font-medium">Click to upload or drag and drop</p>
                        <p className="text-sm text-gray-500">PDF files only, up to 50MB</p>
                      </>
                    )}
                  </div>
                </div>
                
                {uploadProgress > 0 && (
                  <div className="mt-4">
                    <div className="flex justify-between text-sm mb-2">
                      <span>Processing document...</span>
                      <span>{uploadProgress}%</span>
                    </div>
                    <Progress value={uploadProgress} className="w-full" />
                  </div>
                )}
              </CardContent>
            </Card>

            <div className="grid md:grid-cols-3 gap-6">
              <Card className="bg-gradient-to-br from-green-50 to-emerald-100 border-green-200">
                <CardContent className="p-6">
                  <div className="flex items-center gap-3 mb-3">
                    <Zap className="h-6 w-6 text-green-600" />
                    <h3 className="font-semibold text-green-800">AI Summarization</h3>
                  </div>
                  <p className="text-sm text-green-700">
                    Automatic generation of concise summaries highlighting key findings and methodology.
                  </p>
                </CardContent>
              </Card>
              
              <Card className="bg-gradient-to-br from-blue-50 to-cyan-100 border-blue-200">
                <CardContent className="p-6">
                  <div className="flex items-center gap-3 mb-3">
                    <Search className="h-6 w-6 text-blue-600" />
                    <h3 className="font-semibold text-blue-800">Natural Language Query</h3>
                  </div>
                  <p className="text-sm text-blue-700">
                    Ask questions about your documents in plain English and get precise answers.
                  </p>
                </CardContent>
              </Card>
              
              <Card className="bg-gradient-to-br from-purple-50 to-violet-100 border-purple-200">
                <CardContent className="p-6">
                  <div className="flex items-center gap-3 mb-3">
                    <Shield className="h-6 w-6 text-purple-600" />
                    <h3 className="font-semibold text-purple-800">Responsible AI</h3>
                  </div>
                  <p className="text-sm text-purple-700">
                    Built-in safeguards including confidence scoring and hallucination detection.
                  </p>
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          {/* Library Tab */}
          <TabsContent value="library" className="space-y-6">
            <div className="flex justify-between items-center">
              <h2 className="text-2xl font-bold">Document Library</h2>
              <Badge variant="secondary" className="text-sm">
                {documents.length} {documents.length === 1 ? 'document' : 'documents'}
              </Badge>
            </div>

            <div className="grid gap-4">
              {documents.map((doc) => (
                <Card 
                  key={doc.id} 
                  className={`cursor-pointer transition-all duration-300 hover:shadow-lg hover:scale-[1.02] ${
                    selectedDocument?.id === doc.id ? 'ring-2 ring-blue-500 bg-blue-50' : ''
                  }`}
                  onClick={() => selectDocument(doc)}
                >
                  <CardContent className="p-6">
                    <div className="flex items-start justify-between">
                      <div className="flex-1">
                        <h3 className="font-semibold text-lg mb-2">{doc.filename}</h3>
                        <p className="text-sm text-gray-600 mb-3 line-clamp-3">
                          {doc.summary || doc.metadata?.content_preview || 'No summary available'}
                        </p>
                        <div className="flex flex-wrap gap-2 text-xs text-gray-500">
                          <span className="flex items-center gap-1">
                            <FileText className="h-3 w-3" />
                            {doc.page_count} pages
                          </span>
                          <span className="flex items-center gap-1">
                            <Clock className="h-3 w-3" />
                            {new Date(doc.upload_date).toLocaleDateString()}
                          </span>
                          <span>
                            {doc.word_count.toLocaleString()} words
                          </span>
                        </div>
                      </div>
                      <div className="ml-4">
                        <Button 
                          variant="outline" 
                          size="sm"
                          onClick={(e) => {
                            e.stopPropagation();
                            selectDocument(doc);
                          }}
                        >
                          <Search className="h-4 w-4 mr-1" />
                          Query
                        </Button>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
              
              {documents.length === 0 && (
                <Card className="border-dashed border-2 border-gray-300">
                  <CardContent className="text-center py-12">
                    <FileText className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                    <p className="text-gray-500">No documents uploaded yet</p>
                    <Button 
                      onClick={() => setActiveTab('upload')} 
                      className="mt-4"
                      variant="outline"
                    >
                      Upload Your First Document
                    </Button>
                  </CardContent>
                </Card>
              )}
            </div>
          </TabsContent>

          {/* Query Tab */}
          <TabsContent value="query" className="space-y-6">
            {selectedDocument ? (
              <>
                <Card className="bg-gradient-to-r from-blue-50 to-indigo-50 border-blue-200">
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <FileText className="h-5 w-5" />
                      {selectedDocument.filename}
                    </CardTitle>
                    <CardDescription>
                      Ask questions about this document in natural language
                    </CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-4">
                      <Textarea
                        placeholder="What are the key findings? What methodology was used? What are the conclusions?"
                        value={currentQuery}
                        onChange={(e) => setCurrentQuery(e.target.value)}
                        className="min-h-[100px]"
                      />
                      <Button 
                        onClick={handleQuery} 
                        disabled={loading || !currentQuery.trim()}
                        className="w-full"
                      >
                        {loading ? 'Processing...' : 'Ask Question'}
                        <Search className="h-4 w-4 ml-2" />
                      </Button>
                    </div>
                  </CardContent>
                </Card>

                {/* Query Results */}
                <div className="space-y-4">
                  <h3 className="text-xl font-semibold">Query History</h3>
                  {queries.map((query) => (
                    <Card key={query.id} className="overflow-hidden">
                      <CardContent className="p-6">
                        <div className="space-y-4">
                          <div className="flex items-start justify-between">
                            <h4 className="font-medium text-gray-900">{query.question}</h4>
                            <div className="flex items-center gap-2 text-xs">
                              <Badge 
                                variant={getRiskBadgeVariant(query.hallucination_risk)}
                                className="text-xs"
                              >
                                {query.hallucination_risk} risk
                              </Badge>
                              {query.flagged && (
                                <AlertTriangle className="h-4 w-4 text-orange-500" />
                              )}
                            </div>
                          </div>
                          
                          <div className="bg-gray-50 rounded-lg p-4">
                            <p className="text-gray-800">{query.answer}</p>
                          </div>
                          
                          <div className="flex items-center justify-between text-sm text-gray-500">
                            <div className="flex items-center gap-4">
                              <span className={`font-medium ${getConfidenceColor(query.confidence_score)}`}>
                                Confidence: {(query.confidence_score * 100).toFixed(1)}%
                              </span>
                              <span>
                                {new Date(query.timestamp).toLocaleString()}
                              </span>
                            </div>
                            {query.flagged && (
                              <Alert className="max-w-md">
                                <AlertTriangle className="h-4 w-4" />
                                <AlertDescription className="text-xs">
                                  This response was flagged for review due to low confidence or high hallucination risk.
                                </AlertDescription>
                              </Alert>
                            )}
                          </div>
                        </div>
                      </CardContent>
                    </Card>
                  ))}
                  
                  {queries.length === 0 && (
                    <Card className="border-dashed border-2 border-gray-300">
                      <CardContent className="text-center py-8">
                        <Search className="h-8 w-8 text-gray-400 mx-auto mb-2" />
                        <p className="text-gray-500">No queries yet for this document</p>
                      </CardContent>
                    </Card>
                  )}
                </div>
              </>
            ) : (
              <Card className="border-dashed border-2 border-gray-300">
                <CardContent className="text-center py-12">
                  <Search className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                  <p className="text-gray-500 mb-4">Select a document to start querying</p>
                  <Button 
                    onClick={() => setActiveTab('library')} 
                    variant="outline"
                  >
                    Go to Library
                  </Button>
                </CardContent>
              </Card>
            )}
          </TabsContent>

          {/* Metrics Tab */}
          <TabsContent value="metrics" className="space-y-6">
            <div className="flex items-center gap-2 mb-6">
              <Shield className="h-6 w-6 text-blue-600" />
              <h2 className="text-2xl font-bold">Responsible AI Metrics</h2>
            </div>

            {metrics && (
              <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
                <Card className="bg-gradient-to-br from-blue-50 to-blue-100 border-blue-200">
                  <CardContent className="p-6 text-center">
                    <div className="text-3xl font-bold text-blue-600 mb-2">
                      {metrics.total_queries}
                    </div>
                    <p className="text-sm text-blue-700">Total Queries</p>
                  </CardContent>
                </Card>

                <Card className="bg-gradient-to-br from-green-50 to-green-100 border-green-200">
                  <CardContent className="p-6 text-center">
                    <div className="text-3xl font-bold text-green-600 mb-2">
                      {(metrics.average_confidence * 100).toFixed(1)}%
                    </div>
                    <p className="text-sm text-green-700">Avg Confidence</p>
                  </CardContent>
                </Card>

                <Card className="bg-gradient-to-br from-orange-50 to-orange-100 border-orange-200">
                  <CardContent className="p-6 text-center">
                    <div className="text-3xl font-bold text-orange-600 mb-2">
                      {metrics.flagged_queries}
                    </div>
                    <p className="text-sm text-orange-700">Flagged Responses</p>
                  </CardContent>
                </Card>

                <Card className="bg-gradient-to-br from-red-50 to-red-100 border-red-200">
                  <CardContent className="p-6 text-center">
                    <div className="text-3xl font-bold text-red-600 mb-2">
                      {metrics.high_risk_responses}
                    </div>
                    <p className="text-sm text-red-700">High Risk Responses</p>
                  </CardContent>
                </Card>
              </div>
            )}

            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Shield className="h-5 w-5" />
                  AI Safety Features
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-6">
                <div className="grid md:grid-cols-3 gap-6">
                  <div className="text-center p-4 bg-green-50 rounded-lg">
                    <CheckCircle className="h-8 w-8 text-green-600 mx-auto mb-3" />
                    <h3 className="font-semibold text-green-800">Confidence Scoring</h3>
                    <p className="text-sm text-green-700 mt-2">
                      Every AI response includes a confidence score based on answer quality and document relevance.
                    </p>
                  </div>
                  
                  <div className="text-center p-4 bg-blue-50 rounded-lg">
                    <Eye className="h-8 w-8 text-blue-600 mx-auto mb-3" />
                    <h3 className="font-semibold text-blue-800">Hallucination Detection</h3>
                    <p className="text-sm text-blue-700 mt-2">
                      Automated detection of potentially misleading or fabricated information in AI responses.
                    </p>
                  </div>
                  
                  <div className="text-center p-4 bg-purple-50 rounded-lg">
                    <TrendingUp className="h-8 w-8 text-purple-600 mx-auto mb-3" />
                    <h3 className="font-semibold text-purple-800">Audit Logging</h3>
                    <p className="text-sm text-purple-700 mt-2">
                      Complete logging of all queries and responses for accountability and continuous improvement.
                    </p>
                  </div>
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
}

export default App;