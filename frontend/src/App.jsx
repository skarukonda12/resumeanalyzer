import { useState } from "react";
import axios from "axios";

function App() {

  const [resumeFile, setResumeFile] = useState(null);
  const [jobFile, setJobFile] = useState(null);
  const[result, setresult]=useState(null);
  const [history,sethistory]=useState([]);
  const [analytics, setAnalytics] = useState(null);
  const handleanalyze=async ()=>
    {
      console.log("button clicked")
      console.log(resumeFile)
      console.log(jobFile)
      const formdata=new FormData()
      formdata.append('resume_file',resumeFile)
      formdata.append("job_file",jobFile)
      const response=await axios.post(
          "http://127.0.0.1:8000/analyze",
           formdata
        )
        setresult(response.data)
        

    }
    const getanaylitics= async ()=>{
      const respond = await axios.get("http://127.0.0.1:8000/analytics")
      setAnalytics(respond.data)
    }
    const fetchHistory = async () => {
      const response = await axios.get("http://127.0.0.1:8000/history");
      sethistory(response.data);
    };

  return (
    <div>
      <h1>AI Resume Analyzer</h1>

      <br />

      <input
        type="file"
        onChange={(e) => setResumeFile(e.target.files[0])}
      />

      <br /><br />

      <input
        type="file"
        onChange={(e) => setJobFile(e.target.files[0])}
      />
      <button onClick={handleanalyze}>
   Analyze 
     </button>
     {result && (
  <div>
    <h2>ATS Score: {result.score}</h2>

    <h3>Matched Skills</h3>
    <p>{result.matched_skills.join(", ")}</p>

    <h3>Missing Skills</h3>
    <p>{result.missing_skills.join(", ")}</p>

    <h3>Feedback</h3>
    <p>{result.feedback}</p>
    <h3>llmfeedback</h3>
    <p>{result.llm_feedback}</p>
  </div>
)}
<button onClick={fetchHistory}>
  View History
</button>
{history.length > 0 && (
  <div>
    <h2>Previous Resume Analyses</h2>

    {history.map((item) => (
      <div key={item.id}>
        <p><b>Filename:</b> {item.filename}</p>
        <p><b>Score:</b> {item.score}</p>
        <p><b>Matched Skills:</b> {item.matched_skills}</p>
        <p><b>Missing Skills:</b> {item.required_skills}</p>
        <p><b>Feedback:</b> {item.feedback}</p>
        <hr />
      </div>
    ))}

  </div>

)}
<button onClick={getanaylitics}>
  View Analytics
</button>
{analytics && (
  <div>
    <h2>Analytics Dashboard</h2>

    <p>Total Resumes: {analytics.total_resumes}</p>
    <p>Average Score: {analytics.average_score}</p>
    <p>Highest Score: {analytics.highest_score}</p>
    <p>Lowest Score: {analytics.lowest_score}</p>
  </div>
)}
    </div>

     
    
   
  );
}
 

export default App;