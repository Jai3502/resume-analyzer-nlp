import re
import nltk

from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer
  
# nlp pipline  
lemmatizer = WordNetLemmatizer()

stop_words = set(stopwords.words('english'))

def clean_text(text):

   text = text.lower()

   text = re.sub(r'[^a-zA-Z ]',' ',text)

   tokens = word_tokenize(text)

   tokens = [
       lemmatizer.lemmatize(word)
       for word in tokens
       if word not in stop_words
   ]

   return tokens

text = " "
tokens = clean_text(text)

pos_tags = nltk.pos_tag(tokens)

print(pos_tags)

#  ner (name entity recognition)
import spacy

nlp = spacy.load("en_core_web_sm")

doc = nlp(text)

for ent in doc.ents:
   print(ent.text, ent.label_)