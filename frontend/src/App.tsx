import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { HomePage } from './pages/HomePage';
import { PromptDetailPage } from './pages/PromptDetailPage';
import { CreatePromptPage } from './pages/CreatePromptPage';
import { Layout } from './components/Layout';
import { Toaster } from './components/ui/sonner'; // For shadcn/ui sonner

function App() {
  return (
    <Router>
      <Layout>
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/create" element={<CreatePromptPage />} />
          <Route path="/prompts/:id" element={<PromptDetailPage />} />
        </Routes>
      </Layout>
      <Toaster />
    </Router>
  );
}

export default App;