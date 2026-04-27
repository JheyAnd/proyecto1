import React, { useState } from 'react';
import axios from 'axios';
import { FileText, Download, Loader2, CheckCircle2, AlertCircle, FileJson, ArrowRight } from 'lucide-react';

const API_BASE_URL = 'http://localhost:8000/api';

function App() {
  const [inputText, setInputText] = useState('');
  const [nodes, setNodes] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState(false);

  const handleAnalyze = async () => {
    if (!inputText.trim()) {
      setError('Por favor, ingresa el texto que deseas formatear.');
      return;
    }

    setLoading(true);
    setError('');
    setSuccess(false);
    
    try {
      const response = await axios.post(`${API_BASE_URL}/analizar`, {
        texto: inputText
      });
      setNodes(response.data);
      setSuccess(true);
    } catch (err) {
      setError(err.response?.data?.detail || 'Ocurrió un error al analizar el texto. Por favor, intenta de nuevo.');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleDownload = async () => {
    if (nodes.length === 0) return;

    try {
      // Configuramos axios para recibir un blob (archivo binario)
      const response = await axios.post(`${API_BASE_URL}/exportar`, {
        nodos: nodes
      }, {
        responseType: 'blob'
      });

      // Crear URL del blob y forzar la descarga
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', 'Documento_Formateado_APA7.docx');
      document.body.appendChild(link);
      link.click();
      
      // Limpiar
      link.parentNode.removeChild(link);
      window.URL.revokeObjectURL(url);
    } catch (err) {
      setError('Ocurrió un error al descargar el documento.');
      console.error(err);
    }
  };

  const renderNodePreview = (node, index) => {
    const isHeading = node.node_type === 'heading';
    const isBlockquote = node.node_type === 'blockquote';
    const isReference = node.node_type === 'reference';

    let nodeStyle = "p-3 mb-2 rounded-lg text-sm border bg-white ";
    
    if (isHeading) {
      nodeStyle += "border-blue-300 border-l-4 border-l-blue-600 bg-blue-50";
    } else if (isBlockquote) {
      nodeStyle += "border-gray-300 bg-gray-100 ml-8 italic";
    } else if (isReference) {
      nodeStyle += "border-green-200 border-l-4 border-l-green-500 bg-green-50";
    } else {
      nodeStyle += "border-gray-200";
    }

    return (
      <div key={index} className={nodeStyle}>
        <div className="flex justify-between items-center mb-1">
          <span className="text-xs font-bold uppercase text-gray-500 tracking-wider">
            {node.node_type} 
            {isHeading && ` (Nivel ${node.attributes?.heading_level})`}
          </span>
          {(node.attributes?.citation_authors?.length > 0) && (
            <span className="bg-yellow-100 text-yellow-800 text-xs px-2 py-0.5 rounded-full font-medium">
              Cita detectada ({node.attributes.citation_year})
            </span>
          )}
        </div>
        <p className="text-gray-800 whitespace-pre-wrap">{node.raw_text}</p>
      </div>
    );
  };

  return (
    <div className="min-h-screen flex flex-col font-sans">
      {/* Header */}
      <header className="bg-apa-primary text-white shadow-md py-4 px-6 flex items-center justify-between z-10">
        <div className="flex items-center space-x-3">
          <FileText size={28} className="text-apa-accent" />
          <div>
            <h1 className="text-xl font-bold leading-tight">Editor APA 7 Pro</h1>
            <p className="text-blue-200 text-xs">Formateo Automático por IA</p>
          </div>
        </div>
        <div className="text-sm font-medium bg-apa-secondary px-3 py-1.5 rounded-md flex items-center space-x-2">
           <FileJson size={16} />
           <span>JSON a Word</span>
        </div>
      </header>

      {/* Main Content: Split Screen */}
      <main className="flex-1 flex overflow-hidden">
        
        {/* Left Column: Input & Guide */}
        <div className="w-1/2 flex flex-col border-r border-gray-200 bg-white">
          
          {/* Guía de Usuario Rápida */}
          <div className="px-4 py-3 bg-blue-50 border-b border-blue-100">
            <h3 className="text-sm font-bold text-blue-800 flex items-center mb-2">
              <CheckCircle2 size={16} className="mr-2" />
              Guía de Formato para el Motor Determinista
            </h3>
            <div className="grid grid-cols-2 gap-4 text-xs text-blue-700">
              <ul className="list-disc ml-4 space-y-1">
                <li><strong>Títulos Lvl 1:</strong> Escribir en MAYÚSCULAS o usar <code className="bg-blue-100 px-1 rounded">1.</code></li>
                <li><strong>Títulos Lvl 2+:</strong> Usar numeración <code className="bg-blue-100 px-1 rounded">1.1</code>, <code className="bg-blue-100 px-1 rounded">1.1.1</code></li>
              </ul>
              <ul className="list-disc ml-4 space-y-1">
                <li><strong>Citas Largas:</strong> Automático si superas las 40 palabras.</li>
                <li><strong>Referencias:</strong> Colócalas al final del documento.</li>
              </ul>
            </div>
          </div>

          <div className="p-4 bg-gray-50 border-b border-gray-200 flex justify-between items-center">
            <h2 className="font-semibold text-gray-700 flex items-center">
              <span className="bg-blue-100 text-blue-800 w-6 h-6 flex items-center justify-center rounded-full mr-2 text-sm">1</span>
              Ingresar Texto
            </h2>
          </div>
          <div className="flex-1 p-4 flex flex-col">
            <textarea
              className="flex-1 w-full p-4 border border-gray-300 rounded-lg focus:ring-2 focus:ring-apa-secondary focus:border-apa-secondary resize-none outline-none transition-all shadow-sm"
              placeholder="Pega aquí el contenido en bruto de tu documento Word o texto plano..."
              value={inputText}
              onChange={(e) => setInputText(e.target.value)}
            />
            <div className="mt-4">
              <button
                onClick={handleAnalyze}
                disabled={loading || !inputText.trim()}
                className="w-full flex items-center justify-center space-x-2 bg-apa-primary hover:bg-blue-800 text-white py-4 rounded-lg font-bold text-lg shadow-lg hover:shadow-xl transition-all disabled:opacity-70 disabled:cursor-not-allowed"
              >
                {loading ? (
                  <>
                    <Loader2 className="animate-spin" size={24} />
                    <span>Procesando con IA...</span>
                  </>
                ) : (
                  <>
                    <span>Analizar y Formatear a APA 7</span>
                    <ArrowRight size={24} />
                  </>
                )}
              </button>
            </div>
            {error && (
              <div className="mt-4 p-3 bg-red-50 border border-red-200 text-red-700 rounded-lg flex items-start space-x-2">
                <AlertCircle className="shrink-0 mt-0.5" size={18} />
                <span className="text-sm">{error}</span>
              </div>
            )}
          </div>
        </div>

        {/* Right Column: Preview & Output */}
        <div className="w-1/2 flex flex-col bg-gray-50">
          <div className="p-4 bg-white border-b border-gray-200 flex justify-between items-center shadow-sm z-0">
            <h2 className="font-semibold text-gray-700 flex items-center">
              <span className="bg-green-100 text-green-800 w-6 h-6 flex items-center justify-center rounded-full mr-2 text-sm">2</span>
              Vista Previa de Estructura
            </h2>
            {success && nodes.length > 0 && (
              <button
                onClick={handleDownload}
                className="flex items-center space-x-2 bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded-md font-semibold text-sm shadow transition-colors"
              >
                <Download size={18} />
                <span>Descargar .docx</span>
              </button>
            )}
          </div>
          
          <div className="flex-1 p-4 overflow-y-auto">
            {loading ? (
              <div className="h-full flex flex-col items-center justify-center text-gray-400 space-y-4">
                <Loader2 className="animate-spin text-apa-secondary" size={48} />
                <p className="font-medium">Identificando jerarquía, citas y referencias...</p>
                <p className="text-xs text-gray-500 max-w-xs text-center">
                  El motor de IA está clasificando cada fragmento de texto según las reglas de APA 7.
                </p>
              </div>
            ) : nodes.length > 0 ? (
              <div className="space-y-2">
                <div className="mb-4 p-3 bg-green-50 text-green-800 border border-green-200 rounded-lg flex items-center space-x-2">
                  <CheckCircle2 className="shrink-0" size={20} />
                  <span className="text-sm font-medium">Análisis completado. Se identificaron {nodes.length} nodos estructurales.</span>
                </div>
                {nodes.map((node, index) => renderNodePreview(node, index))}
              </div>
            ) : (
              <div className="h-full flex flex-col items-center justify-center text-gray-400 border-2 border-dashed border-gray-300 rounded-xl m-4">
                <FileJson size={64} className="mb-4 opacity-50 text-gray-300" />
                <p className="font-medium text-lg text-gray-500">Esperando contenido</p>
                <p className="text-sm text-gray-400 mt-2 text-center max-w-sm">
                  Los resultados del análisis se mostrarán aquí. Revisa la estructura antes de generar el documento Word.
                </p>
              </div>
            )}
          </div>
        </div>

      </main>
    </div>
  );
}

export default App;
