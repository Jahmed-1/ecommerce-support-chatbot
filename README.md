\# E-commerce Customer Support Chatbot



This project is a rule-based customer support chatbot built using Python and Streamlit.  

It simulates an e-commerce support assistant that can handle common customer queries such as order tracking, cancellations, refunds, delivery issues, payment problems, and account login questions.



The goal of this project was to design a lightweight automation system using structured data and rule-based logic instead of machine learning.



---



\## Project Overview



The chatbot works using a structured JSON dataset that defines different intents.  

Each intent includes example user phrases, priority levels, required entities (such as order ID or email), and predefined responses.



The system performs basic text preprocessing and uses similarity scoring to determine the most appropriate intent. It also extracts structured information such as order IDs and email addresses using regular expressions.



All user interactions are logged, and a simple analytics dashboard is included to monitor chatbot performance.



---



\## How the System Works



\### Intent Dataset



The chatbot uses a structured file located at:



data/intents.json



Each intent contains:

\- tag (intent name)

\- patterns (example phrases)

\- priority (used for tie-breaking)

\- required\_entities (such as order\_id or email)

\- regex rules for entity extraction

\- predefined responses



Example entities:

\- Order ID format: ORD12345

\- Email format: user@example.com



---



\### Text Processing



User input goes through:

\- Lowercasing

\- Punctuation removal

\- Tokenization

\- Jaccard similarity scoring



The intent with the highest score and priority is selected.



---



\### Clarification and Confidence Handling



If the similarity score is below a defined threshold, the system returns a fallback response.



If an intent requires structured information (for example, an order ID) and it is missing, the chatbot asks a clarification question.



---



\### Logging and Analytics



All conversations are stored in:



chat\_log.csv



The Streamlit analytics view shows:

\- Fallback rate

\- Most frequent intents

\- Average confidence score

\- Recent conversation logs



This allows evaluation and improvement of the rule-based logic.



---



\## Running the Application



Install dependencies:



pip install streamlit pandas



Run the application:



streamlit run app.py



---



\## Project Structure



ecommerce-support-chatbot/



data/

\- intents.json



src/

\- preprocess.py

\- matcher.py

\- logger.py

\- analytics.py



app.py  

README.md  

.gitignore  



---



\## Skills Demonstrated



\- Data structuring using JSON schema

\- Rule-based NLP design

\- Regular expression entity extraction

\- Confidence scoring and fallback logic

\- Logging and basic analytics

\- Streamlit-based user interface

\- Modular Python project organization



---



\## Possible Improvements



\- Add a machine learning-based intent classifier

\- Add multilingual support

\- Deploy the application online

\- Add unit tests



---



Author:  

Junaid Ahmed  

M.Sc. Artificial Intelligence — BTU Cottbus  

Python | SQL | Data Analysis

