import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

documents = [
    {
        "source": "attendance_policy.txt",
        "text": "Employees must report to work on time and record their attendance daily. Employees should inform their manager when they are unable to attend work. Attendance records are maintained by the HR department."
    },
    {
        "source": "leave_policy.txt",
        "text": "Employees are eligible for annual leave according to company policy. Sick leave requires notification to the reporting manager. Leave applications must be submitted through the HR portal and approved by the manager."
    },
    {
        "source": "salary_policy.txt",
        "text": "Employee salaries are paid on the last working day of every month. Basic salary is determined by the employee's compensation agreement. Salary deductions may include provident fund and applicable tax. Payslips are available through the employee portal."
    },
    {
        "source": "work_from_home_policy.txt",
        "text": "Employees may request work from home with prior manager approval. Remote employees must remain available during normal working hours from 9:00 AM to 6:00 PM. Employees must attend scheduled online meetings and protect confidential company information."
    },
    {
        "source": "performance_policy.txt",
        "text": "Employee performance is reviewed annually. Managers evaluate employees based on productivity, quality of work, teamwork, attendance and achievement of assigned goals. Employees receive feedback during performance review meetings."
    },
    {
        "source": "training_policy.txt",
        "text": "New employees attend an onboarding program during their first week. Technical training is provided according to job responsibilities. Employees can request additional training through their reporting manager."
    },
    {
        "source": "employee_directory.txt",
        "text": "Arun works in the IT department as a Developer. Priya works in the HR department as an HR Executive. Karthik works in the Finance department as an Accountant. Divya works in the IT department as a Tester. Rahul works in the Sales department as a Sales Executive."
    },
    {
        "source": "employee_directory.txt",
        "text": "Meena works in the HR department as an HR Manager. Vijay works in the IT department. Employees can contact HR for employee directory corrections and department-related queries."
    },
    {
        "source": "benefits_policy.txt",
        "text": "Eligible full-time employees can enroll in the company health insurance plan. Employees should contact HR for policy coverage, dependent enrollment and claim assistance. Benefit details are provided during employee onboarding."
    },
    {
        "source": "resignation_policy.txt",
        "text": "Employees who wish to resign must submit a formal resignation letter to their reporting manager. The notice period is determined by the employment agreement. Employees must complete knowledge transfer and return company assets before their last working day."
    }
]

questions = [
    ("Q01", "How should employees record attendance?", "Employees must record their attendance daily.", "attendance_policy.txt"),
    ("Q02", "Who maintains attendance records?", "The HR department maintains attendance records.", "attendance_policy.txt"),
    ("Q03", "What should employees do if they cannot attend work?", "They should inform their manager.", "attendance_policy.txt"),
    ("Q04", "What time should employees report to work?", "Employees must report to work on time.", "attendance_policy.txt"),
    ("Q05", "Is daily attendance recording required?", "Yes, employees must record attendance daily.", "attendance_policy.txt"),

    ("Q06", "How do employees apply for leave?", "Leave applications must be submitted through the HR portal.", "leave_policy.txt"),
    ("Q07", "Who approves leave applications?", "The manager approves leave applications.", "leave_policy.txt"),
    ("Q08", "What is required for sick leave?", "Employees must notify their reporting manager.", "leave_policy.txt"),
    ("Q09", "Are employees eligible for annual leave?", "Yes, according to company policy.", "leave_policy.txt"),
    ("Q10", "Where should leave applications be submitted?", "Through the HR portal.", "leave_policy.txt"),

    ("Q11", "When are employee salaries paid?", "On the last working day of every month.", "salary_policy.txt"),
    ("Q12", "Where can employees access their payslips?", "Through the employee portal.", "salary_policy.txt"),
    ("Q13", "What deductions may apply to salary?", "Provident fund and applicable tax.", "salary_policy.txt"),

    ("Q14", "Can employees request work from home?", "Yes, with prior manager approval.", "work_from_home_policy.txt"),
    ("Q15", "What are remote working hours?", "9:00 AM to 6:00 PM.", "work_from_home_policy.txt"),
    ("Q16", "What must remote employees attend?", "Scheduled online meetings.", "work_from_home_policy.txt"),

    ("Q17", "How often is employee performance reviewed?", "Annually.", "performance_policy.txt"),
    ("Q18", "Who evaluates employee performance?", "Managers evaluate employee performance.", "performance_policy.txt"),
    ("Q19", "What factors are considered in performance reviews?", "Productivity, quality, teamwork, attendance and assigned goals.", "performance_policy.txt"),

    ("Q20", "When do new employees attend onboarding?", "During their first week.", "training_policy.txt"),
    ("Q21", "How can employees request additional training?", "Through their reporting manager.", "training_policy.txt"),

    ("Q22", "Which department does Arun work in?", "IT.", "employee_directory.txt"),
    ("Q23", "What is Priya's designation?", "HR Executive.", "employee_directory.txt"),
    ("Q24", "Which department does Karthik work in?", "Finance.", "employee_directory.txt"),
    ("Q25", "What is Divya's designation?", "Tester.", "employee_directory.txt"),
    ("Q26", "Which department does Meena work in?", "HR.", "employee_directory.txt"),

    ("Q27", "Who can enroll in company health insurance?", "Eligible full-time employees.", "benefits_policy.txt"),
    ("Q28", "Who should employees contact for benefit claims?", "HR.", "benefits_policy.txt"),

    ("Q29", "How should employees submit resignation?", "Submit a formal resignation letter to their reporting manager.", "resignation_policy.txt"),
    ("Q30", "What must employees return before their last working day?", "Company assets.", "resignation_policy.txt")
]


def main():
    documents_path = ROOT / "documents.json"
    questions_path = ROOT / "golden_30.jsonl"

    documents_path.write_text(
        json.dumps(documents, indent=4),
        encoding="utf-8"
    )

    with open(questions_path, "w", encoding="utf-8") as file:
        for qid, question, answer, source in questions:
            record = {
                "question_id": qid,
                "question": question,
                "ground_truth": answer,
                "expected_source": source
            }
            file.write(json.dumps(record) + "\n")

    print("DATASET CREATED SUCCESSFULLY!")
    print("Documents:", len(documents))
    print("Golden questions:", len(questions))
    print("Output:", documents_path)
    print("Output:", questions_path)


if __name__ == "__main__":
    main()

