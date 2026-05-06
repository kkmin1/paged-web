import lorem

# 사용자로부터 생성할 문장 수를 입력받기
try:
    line_count = int(input("생성할 문장의 줄수를 입력하세요: "))
except ValueError:
    print("숫자만 입력 가능합니다. 기본값인 100줄로 진행합니다.")
    line_count = 100

# 입력받은 수만큼 문장 생성
sentences = [lorem.sentence() for _ in range(line_count)]

# HTML 파일 생성
file_name = f"random_sentences.html"
with open(file_name, "w", encoding="utf-8") as f:
    f.write("<!DOCTYPE html>\n<html>\n<head>\n<meta charset='utf-8'>\n")
    f.write(f"<title>{line_count} Lorem Sentences</title>\n</head>\n<body>\n")
    
    for s in sentences:
        f.write(f"  <p>{s}</p>\n")
        
    f.write("</body>\n</html>")

print(f"성공적으로 {line_count}줄 문장 파일을 생성했습니다!")
