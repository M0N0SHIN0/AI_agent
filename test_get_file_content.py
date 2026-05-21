from functions.get_file_content import get_file_content 

result0 = get_file_content("calculator", "lorem.txt")
print(result0[-100:])
print(len(result0))

result1 = get_file_content("calculator", "main.py")
print(result1)

result2 = get_file_content("calculator", "pkg/calculator.py")
print(result2)

result3 = get_file_content("calculator", "/bin/cat")              # should error
print(result3)

result4 = get_file_content("calculator", "pkg/does_not_exist.py") # should error
print(result4)
