
import { useRef, useState } from "react";
import api from "../services/api";

const MAX_FILE_SIZE = 10 * 1024 * 1024;

const DocumentUpload = ({ onUploaded, selectedDocument }) => {
  const fileRef = useRef(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const handleUpload = async (e) => {
    const file = e.target.files?.[0];

    if (!file) return;

    setError("");
    setSuccess("");

    const allowed = ["pdf", "docx", "txt"];
    const extension = file.name.split(".").pop().toLowerCase();

    if (!allowed.includes(extension)) {
      setError("Only PDF, DOCX and TXT files are supported.");
      e.target.value = "";
      return;
    }

    if (file.size > MAX_FILE_SIZE) {
      setError("Maximum document size is 10 MB.");
      e.target.value = "";
      return;
    }

    if (file.size === 0) {
      setError("The selected document is empty.");
      e.target.value = "";
      return;
    }

    const formData = new FormData();
    formData.append("file", file);

    setLoading(true);

    try {
      const response = await api.post(
        "/api/documents/upload",
        formData
      );

      onUploaded(response.data);

      setSuccess(`${file.name} uploaded successfully.`);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Document upload failed. Please try again."
      );
    } finally {
      setLoading(false);

      if (fileRef.current) {
        fileRef.current.value = "";
      }
    }
  };

  return (
    <section className="document-panel">
      <div className="document-panel-heading">
        <div>
          <span className="section-eyebrow">YOUR KNOWLEDGE SPACE</span>
          <h3>Chat with your documents</h3>
          <p>Upload a document and ask questions about its content.</p>
        </div>

        <div className="document-icon">PDF</div>
      </div>

      <label className="upload-zone">
        <input
          ref={fileRef}
          type="file"
          accept=".pdf,.docx,.txt"
          onChange={handleUpload}
          disabled={loading}
          hidden
        />

        <span className="upload-symbol">↑</span>

        <strong>
          {loading ? "Processing document..." : "Upload a document"}
        </strong>

        <span>Click to browse PDF, DOCX or TXT</span>
        <small>Maximum file size: 10 MB</small>
      </label>

      {loading && (
        <div className="upload-progress">
          <div />
        </div>
      )}

      {error && <p className="status-error">{error}</p>}
      {success && <p className="status-success">{success}</p>}

      {selectedDocument && (
        <div className="selected-document">
          <div className="file-symbol">DOC</div>

          <div className="selected-document-info">
            <strong>{selectedDocument.filename}</strong>
            <span>Ready for document-based questions</span>
          </div>

          <span className="ready-status">Ready</span>
        </div>
      )}
    </section>
  );
};

export default DocumentUpload;
