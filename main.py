hf_api_key = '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'
import requests
from PIL import Image 
import io
import os 
from colorama import init,Fore,Style
import json

init(autoreset=True)

def query_hf_api(api_url,payload=None,files=None,method='post'):
    headers ={'Authorization':f"Bearer {hf_api_key}"}
    try:
        if method.lower()=='post':
            response  = requests.post(api_url,headers=headers,json=payload,files=files)
        else:
            response = requests.get(api_url,headers=headers,params=payload)
        if response.status_code != 200:
            raise Exception(f"status{response.status_code}:{response.text}") 
        return
    except Exception as e:
        print(f'{Fore.RED} Error while calling API:{e}') 
        raise

def get_basic_cap(image,model='nlpconnect/vit-gpt2-image-captioning'):
    print(f'{Fore.YELLOW}Generating basic captions')
    api_url = f"https://api-inference.huggingface.co/models/{model}"
    buffered = io.BytesIO()
    image.svae(buffered,format='JPEG')
    buffered.seek(0)
    headers = {'Authorization':f"Bearer {hf_api_key}"}
    response = requests.post(api_url,headers=headers,data=buffered.read())
    result = response.json()
    if isinstance(result,dict) and "error" in result:
        return f"[Error] {result['error']}"
    caption = result[0].get('generated_text',"No Caption Generated")
    return caption


def generate_text(prompt,model='gpt2',max_new_tokens=60):
    print(f'{Fore.CYAN} Generating text...')
    api_url = f"https://api-inference.huggingface.co/models/{model}"
    payload = {"inputs":prompt,'parameters':{'max_new_tokens':max_new_tokens}}
    text_bytes = query_hf_api(api_url,payload=payload)
    try:
        result = json.loads(text_bytes.decode('utf-8'))
    except Exception as e :
        raise Exception(" Failed to generate text ")
    if isinstance(result.dict) and 'error' in result:
        raise Exception(result['error'])
    generated = result[0].get('generated_text','')
    return generated

def truncate_text(text,word_limit):
    words = text.strip().split()
    return "".join(words[:word_limit])

def print_menu():
    print(f"""{Style.BRIGHT}
          {Fore.GREEN}===========Image to text conversion========
          Select output Type:
          1.Caption(5Words)
          2.Description(30 words)
          3.Summary(50 words)
          4.Exit
          =======================================================
          """)

def main():
    image_path = input(f"{Fore.BLUE}Enter the path of the image for the text generation(eg. test.jpg):{Style.RESET_ALL}")
    if not os.path.exists(image_path):
        print(f"{Fore.RED} The file does not exists")
        return
    try:
        image = Image.open(image_path)
    except Exception as e:
        print(f"{Fore.RED} Could Not open image")
        return
    
    basic_captions = get_basic_cap(image)
    print(f'{Fore.YELLOW} Basic caption:{Style.BRIGHT}{basic_captions}\n')

    while True:
        print_menu()
        choice = input(f"{Fore.CYAN}Enter your choice:{Style.RESET_ALL}")
        if choice == '1':
            caption = truncate_text(basic_captions,5)
            print(f"{Fore.GREEN} Caption of 5 words {Style.BRIGHT}{caption}\n")
        elif choice == '2':
            prompt_text = f"Expand this into 30 words:{basic_captions}"    
            try:
                generated = generate_text(prompt_text,max_new_tokens=40)
                description = truncate_text(generated,30)
                print(f"{Fore.GREEN} Description of 30 words:{Style.Bright}{description}\n")
            except Exception as e:
                print(f"{Fore.RED} Failed to generate")
        elif choice == '3':
            prompt_text = f"Expand this into 50 words:{basic_captions}"    
            try:
                generated = generate_text(prompt_text,max_new_tokens=60)
                summary = truncate_text(generated,50)
                print(f"{Fore.GREEN} Description of 50 words:{Style.Bright}{summary}\n")
            except Exception as e:
                print(f"{Fore.RED} Failed to generate")        
        elif choice=='4':
            print(f"{Fore.GREEN} GoodBye!")
            break
        else:
            print(f"{Fore.RED} Invalid Choice Enter a number between 1-4")

if __name__=='__main__':
    main()

                 
