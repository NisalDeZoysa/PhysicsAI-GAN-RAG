// import React, { useState } from "react";
// import { ChevronDown, ChevronUp, Send, Loader2, BookOpen } from "lucide-react";

// export default function App() {
//   const [question, setQuestion] = useState("");
//   const [numMini, setNumMini] = useState(7);
//   const [k, setK] = useState(5);
//   const [loading, setLoading] = useState(false);
//   const [result, setResult] = useState(null);
//   const [expandedSubs, setExpandedSubs] = useState({});
//   const [error, setError] = useState(null);

//   const handleSubmit = async () => {
//     if (!question.trim()) return;

//     setLoading(true);
//     setError(null);
//     setResult(null);
//     setExpandedSubs({});

//     try {
//       const response = await fetch("http://127.0.0.1:8000/api/answer", {
//         method: "POST",
//         headers: {
//           "Content-Type": "application/json",
//         },
//         body: JSON.stringify({
//           question: question.trim(),
//           num_mini: numMini,
//           k: k,
//         }),
//       });

//       if (!response.ok) {
//         throw new Error(`Error: ${response.statusText}`);
//       }

//       const data = await response.json();
//       setResult(data);
//     } catch (err) {
//       setError(
//         err.message ||
//           "Failed to get answer. Please check if the backend is running."
//       );
//     } finally {
//       setLoading(false);
//     }
//   };

//   const toggleSubAnswer = (index) => {
//     setExpandedSubs((prev) => ({
//       ...prev,
//       [index]: !prev[index],
//     }));
//   };

//   const handleKeyPress = (e) => {
//     if (e.key === "Enter" && !e.shiftKey) {
//       e.preventDefault();
//       handleSubmit();
//     }
//   };

//   return (
//     <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 p-6">
//       <div className="max-w-4xl mx-auto">
//         {/* Header */}
//         <div className="text-center mb-8">
//           <div className="flex items-center justify-center gap-3 mb-3">
//             <BookOpen className="w-10 h-10 text-indigo-600" />
//             <h1 className="text-4xl font-bold text-gray-800">
//               Physics Q&A System
//             </h1>
//           </div>
//           <p className="text-gray-600">
//             Ask questions and get comprehensive answers powered by AI
//           </p>
//         </div>

//         {/* Question Form */}
//         <div className="bg-white rounded-lg shadow-lg p-6 mb-6">
//           <div className="mb-4">
//             <label className="block text-sm font-medium text-gray-700 mb-2">
//               Your Question
//             </label>
//             <textarea
//               value={question}
//               onChange={(e) => setQuestion(e.target.value)}
//               onKeyPress={handleKeyPress}
//               placeholder="What is Newton's second law?"
//               className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent resize-none"
//               rows="3"
//               disabled={loading}
//             />
//           </div>

//           <div className="grid grid-cols-2 gap-4 mb-4">
//             <div>
//               <label className="block text-sm font-medium text-gray-700 mb-2">
//                 Mini Questions: {numMini}
//               </label>
//               <input
//                 type="range"
//                 min="3"
//                 max="15"
//                 value={numMini}
//                 onChange={(e) => setNumMini(parseInt(e.target.value))}
//                 className="w-full"
//                 disabled={loading}
//               />
//             </div>
//             <div>
//               <label className="block text-sm font-medium text-gray-700 mb-2">
//                 K Value: {k}
//               </label>
//               <input
//                 type="range"
//                 min="1"
//                 max="10"
//                 value={k}
//                 onChange={(e) => setK(parseInt(e.target.value))}
//                 className="w-full"
//                 disabled={loading}
//               />
//             </div>
//           </div>

//           <button
//             onClick={handleSubmit}
//             disabled={loading || !question.trim()}
//             className="w-full bg-indigo-600 text-white py-3 px-6 rounded-lg font-medium hover:bg-indigo-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors flex items-center justify-center gap-2"
//           >
//             {loading ? (
//               <>
//                 <Loader2 className="w-5 h-5 animate-spin" />
//                 Processing...
//               </>
//             ) : (
//               <>
//                 <Send className="w-5 h-5" />
//                 Get Answer
//               </>
//             )}
//           </button>
//         </div>

//         {/* Error Message */}
//         {error && (
//           <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg mb-6">
//             <p className="font-medium">Error</p>
//             <p className="text-sm">{error}</p>
//           </div>
//         )}

//         {/* Results */}
//         {result && (
//           <div className="space-y-6">
//             {/* Final Answer */}
//             <div className="bg-white rounded-lg shadow-lg p-6">
//               <h2 className="text-2xl font-bold text-gray-800 mb-4 flex items-center gap-2">
//                 <div className="w-2 h-8 bg-indigo-600 rounded"></div>
//                 Answer
//               </h2>
//               <div className="prose max-w-none">
//                 <p className="text-gray-700 whitespace-pre-line leading-relaxed">
//                   {result.final_answer}
//                 </p>
//               </div>
//             </div>

//             {/* Sub-Questions */}
//             {result.sub_answers && result.sub_answers.length > 0 && (
//               <div className="bg-white rounded-lg shadow-lg p-6">
//                 <h3 className="text-xl font-bold text-gray-800 mb-4">
//                   Supporting Details ({result.sub_answers.length} sub-questions)
//                 </h3>
//                 <div className="space-y-3">
//                   {result.sub_answers.map((sub, index) => (
//                     <div
//                       key={index}
//                       className="border border-gray-200 rounded-lg overflow-hidden hover:border-indigo-300 transition-colors"
//                     >
//                       <button
//                         onClick={() => toggleSubAnswer(index)}
//                         className="w-full px-4 py-3 bg-gray-50 hover:bg-gray-100 flex items-center justify-between text-left transition-colors"
//                       >
//                         <span className="font-medium text-gray-700">
//                           {sub.mini_question}
//                         </span>
//                         {expandedSubs[index] ? (
//                           <ChevronUp className="w-5 h-5 text-gray-500 flex-shrink-0" />
//                         ) : (
//                           <ChevronDown className="w-5 h-5 text-gray-500 flex-shrink-0" />
//                         )}
//                       </button>
//                       {expandedSubs[index] && (
//                         <div className="px-4 py-3 bg-white border-t border-gray-200">
//                           <p className="text-gray-600 whitespace-pre-line leading-relaxed">
//                             {sub.sub_answer}
//                           </p>
//                         </div>
//                       )}
//                     </div>
//                   ))}
//                 </div>
//               </div>
//             )}
//           </div>
//         )}
//       </div>
//     </div>
//   );
// }

import React, { useState } from "react";
import {
  ChevronDown,
  ChevronUp,
  Send,
  Loader2,
  Sparkles,
  Lightbulb,
} from "lucide-react";

export default function App() {
  const [question, setQuestion] = useState("");
  const [numMini, setNumMini] = useState(7);
  const [k, setK] = useState(5);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [expandedSubs, setExpandedSubs] = useState({});
  const [error, setError] = useState(null);

  const handleSubmit = async () => {
    if (!question.trim()) return;

    setLoading(true);
    setError(null);
    setResult(null);
    setExpandedSubs({});

    try {
      const response = await fetch("http://127.0.0.1:8000/api/answer", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          question: question.trim(),
          num_mini: numMini,
          k: k,
        }),
      });

      if (!response.ok) {
        throw new Error(`Error: ${response.statusText}`);
      }

      const data = await response.json();
      setResult(data);
    } catch (err) {
      setError(
        err.message ||
          "Failed to get answer. Please check if the backend is running."
      );
    } finally {
      setLoading(false);
    }
  };

  const toggleSubAnswer = (index) => {
    setExpandedSubs((prev) => ({
      ...prev,
      [index]: !prev[index],
    }));
  };

  const handleKeyPress = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900 p-6">
      <div className="max-w-5xl mx-auto">
        {/* Header with glow effect */}
        <div className="text-center mb-10">
          <div className="flex items-center justify-center gap-3 mb-4">
            <div className="relative">
              <Sparkles className="w-12 h-12 text-indigo-400 animate-pulse" />
              <div className="absolute inset-0 w-12 h-12 bg-indigo-400 blur-xl opacity-30"></div>
            </div>
            <h1 className="text-5xl font-bold bg-gradient-to-r from-indigo-400 via-purple-400 to-pink-400 bg-clip-text text-transparent">
              Physics Q&A System
            </h1>
          </div>
          <p className="text-slate-400 text-lg">
            Ask questions and get comprehensive answers powered by AI
          </p>
        </div>

        {/* Question Form with glass morphism */}
        <div className="bg-slate-800/50 backdrop-blur-xl rounded-2xl shadow-2xl border border-slate-700/50 p-8 mb-8">
          <div className="mb-6">
            <label className="block text-sm font-semibold text-slate-300 mb-3 flex items-center gap-2">
              <Lightbulb className="w-4 h-4 text-indigo-400" />
              Your Question
            </label>
            <textarea
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="What is Newton's second law?"
              className="w-full px-4 py-4 bg-slate-900/50 border border-slate-600 text-slate-100 placeholder-slate-500 rounded-xl focus:ring-2 focus:ring-indigo-500 focus:border-transparent resize-none transition-all duration-200"
              rows="4"
              disabled={loading}
            />
          </div>

          <div className="grid grid-cols-2 gap-6 mb-6">
            <div>
              <label className="block text-sm font-semibold text-slate-300 mb-3">
                Mini Questions:{" "}
                <span className="text-indigo-400">{numMini}</span>
              </label>
              <input
                type="range"
                min="3"
                max="15"
                value={numMini}
                onChange={(e) => setNumMini(parseInt(e.target.value))}
                className="w-full h-2 bg-slate-700 rounded-lg appearance-none cursor-pointer accent-indigo-500"
                disabled={loading}
              />
            </div>
            <div>
              <label className="block text-sm font-semibold text-slate-300 mb-3">
                K Value: <span className="text-indigo-400">{k}</span>
              </label>
              <input
                type="range"
                min="1"
                max="10"
                value={k}
                onChange={(e) => setK(parseInt(e.target.value))}
                className="w-full h-2 bg-slate-700 rounded-lg appearance-none cursor-pointer accent-indigo-500"
                disabled={loading}
              />
            </div>
          </div>

          <button
            onClick={handleSubmit}
            disabled={loading || !question.trim()}
            className="w-full bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-500 hover:to-purple-500 text-white py-4 px-6 rounded-xl font-semibold shadow-lg hover:shadow-indigo-500/50 disabled:from-slate-700 disabled:to-slate-700 disabled:cursor-not-allowed disabled:shadow-none transition-all duration-300 flex items-center justify-center gap-3"
          >
            {loading ? (
              <>
                <Loader2 className="w-5 h-5 animate-spin" />
                <span>Processing your question...</span>
              </>
            ) : (
              <>
                <Send className="w-5 h-5" />
                <span>Get Answer</span>
              </>
            )}
          </button>
        </div>

        {/* Error Message */}
        {error && (
          <div className="bg-red-900/30 backdrop-blur-sm border border-red-500/50 text-red-300 px-6 py-4 rounded-xl mb-8">
            <p className="font-semibold text-red-400 mb-1">Error</p>
            <p className="text-sm">{error}</p>
          </div>
        )}

        {/* Results */}
        {result && (
          <div className="space-y-6">
            {/* Final Answer with gradient border */}
            <div className="relative group">
              <div className="absolute -inset-0.5 bg-gradient-to-r from-indigo-500 to-purple-500 rounded-2xl blur opacity-30 group-hover:opacity-50 transition duration-300"></div>
              <div className="relative bg-slate-800/90 backdrop-blur-xl rounded-2xl shadow-2xl border border-slate-700/50 p-8">
                <div className="flex items-center gap-3 mb-6">
                  <div className="w-1 h-10 bg-gradient-to-b from-indigo-500 to-purple-500 rounded-full"></div>
                  <h2 className="text-3xl font-bold text-slate-100">Answer</h2>
                </div>
                <div className="prose prose-invert max-w-none">
                  <p className="text-slate-300 whitespace-pre-line leading-relaxed text-lg">
                    {result.final_answer}
                  </p>
                </div>
              </div>
            </div>

            {/* Sub-Questions */}
            {result.sub_answers && result.sub_answers.length > 0 && (
              <div className="bg-slate-800/50 backdrop-blur-xl rounded-2xl shadow-2xl border border-slate-700/50 p-8">
                <div className="flex items-center justify-between mb-6">
                  <h3 className="text-2xl font-bold text-slate-100">
                    Supporting Details
                  </h3>
                  <span className="px-4 py-1.5 bg-indigo-500/20 border border-indigo-500/30 text-indigo-300 rounded-full text-sm font-semibold">
                    {result.sub_answers.length} sub-questions
                  </span>
                </div>
                <div className="space-y-4">
                  {result.sub_answers.map((sub, index) => (
                    <div
                      key={index}
                      className="border border-slate-700/50 rounded-xl overflow-hidden hover:border-indigo-500/50 transition-all duration-300"
                    >
                      <button
                        onClick={() => toggleSubAnswer(index)}
                        className="w-full px-6 py-4 bg-slate-900/50 hover:bg-slate-900/70 flex items-center justify-between text-left transition-all duration-200"
                      >
                        <span className="font-semibold text-slate-200 pr-4">
                          {sub.mini_question}
                        </span>
                        {expandedSubs[index] ? (
                          <ChevronUp className="w-5 h-5 text-indigo-400 flex-shrink-0" />
                        ) : (
                          <ChevronDown className="w-5 h-5 text-indigo-400 flex-shrink-0" />
                        )}
                      </button>
                      {expandedSubs[index] && (
                        <div className="px-6 py-5 bg-slate-900/30 border-t border-slate-700/50">
                          <p className="text-slate-400 whitespace-pre-line leading-relaxed">
                            {sub.sub_answer}
                          </p>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
