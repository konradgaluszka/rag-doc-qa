from app.evals.qa_eval import run_qa_eval


if __name__ == '__main__':
    questions = [
        'What are the password reset requirements?',
        'How do I export reports?',
    ]
    for result in run_qa_eval(questions):
        print(result)
