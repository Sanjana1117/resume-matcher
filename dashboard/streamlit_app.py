# dashboard/streamlit_app.py

import requests
import streamlit as st

API_BASE = "http://127.0.0.1:8000"


def upload_resumes_page():
    st.header("Upload Resumes")

    files = st.file_uploader(
        "Upload one or more resume PDFs",
        type=["pdf"],
        accept_multiple_files=True,
    )

    if st.button("Upload and Parse") and files:
        uploaded_resumes = []

        for file in files:
            files_param = {"file": (file.name, file.getvalue(), "application/pdf")}
            try:
                resp = requests.post(f"{API_BASE}/api/resumes/upload", files=files_param)
                if resp.status_code == 200:
                    data = resp.json()
                    resume = data["resume"]
                    uploaded_resumes.append(resume)
                else:
                    st.error(f"{file.name}: upload failed ({resp.status_code})")
            except Exception as e:
                st.error(f"{file.name}: error calling API: {e}")

        if uploaded_resumes:
            st.success("Upload and parsing complete.")
            # Show basic table
            st.subheader("Parsed Resumes (this session)")
            st.dataframe(
                [
                    {
                        "ID": r["id"],
                        "Name": r.get("name"),
                        "Email": r.get("email"),
                        "Phone": r.get("phone"),
                        "Skills Count": len(r.get("skills", [])),
                    }
                    for r in uploaded_resumes
                ]
            )

    st.subheader("All Stored Resumes")
    if st.button("Refresh Resumes"):
        resp = requests.get(f"{API_BASE}/api/resumes")
        if resp.status_code == 200:
            resumes = resp.json()
            if resumes:
                st.dataframe(
                    [
                        {
                            "ID": r["id"],
                            "Name": r.get("name"),
                            "Email": r.get("email"),
                            "Phone": r.get("phone"),
                            "Skills Count": len(r.get("skills", [])),
                        }
                        for r in resumes
                    ]
                )
            else:
                st.info("No resumes stored yet.")
        else:
            st.error("Failed to load resumes list.")


def matching_page():
    st.header("Job–Candidate Matching")

    # Load current resumes
    resp = requests.get(f"{API_BASE}/api/resumes")
    resumes = resp.json() if resp.status_code == 200 else []

    if not resumes:
        st.info("No resumes available. Please upload some first.")
        return

    # Show resume IDs and names for selection
    options = {f'{r.get("name") or "Unknown"} ({r["id"][:8]})': r["id"] for r in resumes}
    selected_labels = st.multiselect(
        "Select resumes to match (leave empty to use all)",
        list(options.keys()),
    )
    selected_ids = [options[label] for label in selected_labels] if selected_labels else None

    title = st.text_input("Job Title", "Data Scientist")
    description = st.text_area(
        "Job Description",
        "Looking for a data scientist with strong Python, SQL and machine learning experience.",
        height=200,
    )

    if st.button("Match Candidates"):
        body = {
            "job": {
                "title": title,
                "description": description,
            },
            "resume_ids": selected_ids,
        }

        try:
            resp = requests.post(f"{API_BASE}/api/jobs/match", json=body)
            if resp.status_code == 200:
                results = resp.json()
                if not results:
                    st.info("No matching results returned.")
                    return

                # Convert to a nice table
                st.subheader("Matched Candidates")
                st.dataframe(
                    [
                        {
                            "Name": r.get("name"),
                            "Email": r.get("email"),
                            "Score": round(r["score"], 3),
                            "Top Skills": ", ".join(r.get("top_skills", [])),
                            "Resume ID": r["resume_id"],
                        }
                        for r in results
                    ]
                )
            else:
                st.error(f"Match API failed: {resp.status_code} - {resp.text}")
        except Exception as e:
            st.error(f"Error calling match API: {e}")


def main():
    st.set_page_config(page_title="Intelligent Resume Matcher", layout="wide")

    st.sidebar.title("Navigation")
    page = st.sidebar.radio("Go to", ["Upload Resumes", "Job–Candidate Matching"])

    st.sidebar.markdown(
        """
        **Note:**  
        Image-only PDFs may parse poorly today.  
        OCR support is planned as a next step.
        """
    )

    if page == "Upload Resumes":
        upload_resumes_page()
    else:
        matching_page()


if __name__ == "__main__":
    main()
