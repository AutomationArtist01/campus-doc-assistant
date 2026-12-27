# Part D: 3 minute demo and pitch

Audience: a university Vice Chancellor. Plain language, no jargon. About 400 words spoken, which is 3 minutes at a calm pace. Speak it in your own words; the lines below are beats, not a script to read.

Code: https://github.com/AutomationArtist01/campus-doc-assistant

Before recording: run `python app.py`, open http://localhost:8000, and **turn Wi-Fi off** so the menu bar shows it. Record the screen with your face in a corner.

| Time | On screen | Say |
|---|---|---|
| 0:00 | Your face | "Sir, every day your students and staff paste university documents into AI tools on the internet. Mark sheets, research drafts, draft question papers. Each one goes to a server you do not own, in a country you did not choose." |
| 0:20 | The laptop, Wi-Fi icon off | "This is a different way. The AI is inside this laptop. I have switched the internet off. Watch." |
| 0:30 | Click "How many total credits is the programme?" | "I gave it the AICTE curriculum for B.Tech AI and Data Science. 157 pages. I ask a question. One second. 163 credits, and it tells me page 15. I click, and the PDF opens at that page. You never have to take its word." |
| 0:55 | Click "Which two text books are prescribed for the Machine Learning course PC208?" | "A harder one. The textbook list is on a different page from the course name. It still finds it and shows the page." |
| 1:15 | Click "What is the hostel fee?" | "Now something the document does not contain. It says it could not find it. It does not guess. For a university, an AI that admits it does not know is worth more than one that sounds clever." |
| 1:35 | Your face | "Why does on device matter for you? Three reasons." |
| 1:40 | Face, or three words on screen: Private, Free to run, Always on | "One, privacy. Student records and unpublished research stay on campus. Nothing crosses your network, so there is nothing to leak and a much simpler answer under the data protection law. Two, cost. There is no bill per question. Ten students or ten thousand, the cost is the laptop you already bought. Three, it works when the internet does not, in the exam hall, in the hostel at night, on a bad network day." |
| 2:15 | The results table from the README | "I will be honest about how good it is. I wrote 25 test questions. It got 21 right. On 3 it gave a wrong answer with confidence, and I can show you exactly which ones and why. That is why every answer shows its page. It answers in about one second and uses under 3 GB of memory, so it runs on an ordinary student laptop." |
| 2:40 | Your face | "Today it reads one curriculum. The same system can read your regulations, your syllabus for every department, your placement handbook. A student asks at midnight and gets the answer with the page number." |
| 2:50 | Your face | "Give me one department and one week. I will load your documents, your faculty write the test questions, and you see the score before you decide anything." |

## If they ask

- **"Is it as good as ChatGPT?"** No. It is a much smaller model. It is good at one job: answering from your documents and showing the source. For that job, small and private beats large and remote.
- **"What does it get wrong?"** Tables, and rules split across a page break. Both are listed in the README with the fix.
- **"What does it need?"** A laptop with 8 GB of memory or more. No server, no subscription.
- **"Who else does this?"** This is the idea behind Planto OS and the PlantoBook AI Campus devices: small models on hardware the campus owns, with data that stays on the campus network.
