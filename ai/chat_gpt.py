import os

from openai import OpenAI
client = OpenAI(api_key=os.getenv('CHAT_GPT'))

def prompt_gpt_sentences(word, language="English"):
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": f"""Create five interesting sentences using the word without '#' that the user enters.
              Number the sentences and write each on a new line (there should be a blank line between sentences).
              Make sure the sentences are clear, interesting and well structured for easy reading.
              Also provide a literate translation after each sentence in Russian and also clarify what the meaning of the user's words is in each sentence.
              Each sentence should include the word in a meaningful context. All sentences should be written in {language}.
              Also give wishes about learning this word in Russian to the user in the end message. For example: come up with sentences yourself! And so on.
              Example:
              1. small plane (meaning decrease)
              малеьнкий самолет(значение уменьшения)"""},
            {"role": "user", "content": word}
        ]
    )
    return response.choices[0].message.content

def check_forbidden_word(word: str) -> bool:
    response = client.moderations.create(input=word)
    return response.results[0].flagged
    
def prompt_photo(word: str):
    response = client.images.generate(
        model="dall-e-3",
        prompt=f"make a picture that will display the meaning of the word: {word}, so that it can be easily remembered",
        n=1,
        size="1024x1024"
    )
    image_url = response.data[0].url
    return image_url