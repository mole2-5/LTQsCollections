def octo_hex():
    """
    This function converts an octal number to a hexadecimal number.
    It prompts the user for an octal number, converts it to decimal,
    and then converts that decimal number to hexadecimal.
    """
    # Prompt the user for an octal number
    octal_num = input("Enter an octal number: ")

    try:
        # Convert the octal number to decimal
        decimal_num = int(octal_num, 8)

        # Convert the decimal number to hexadecimal
        hex_num = hex(decimal_num)

        # Print the result
        print(f"The hexadecimal equivalent of octal {octal_num} is: {hex_num[2:].upper()}")

    except ValueError:
        print("Invalid octal number. Please enter a valid octal number.")

def hex_octo():
    """
    This function converts a hexadecimal number to an octal number.
    It prompts the user for a hexadecimal number, converts it to decimal,
    and then converts that decimal number to octal.
    """
    # Prompt the user for a hexadecimal number
    hex_num = input("Enter a hexadecimal number: ")

    try:
        # Convert the hexadecimal number to decimal
        decimal_num = int(hex_num, 16)

        # Convert the decimal number to octal
        octal_num = oct(decimal_num)

        # Print the result
        print(f"The octal equivalent of hexadecimal {hex_num} is: {octal_num[2:]}")

    except ValueError:
        print("Invalid hexadecimal number. Please enter a valid hexadecimal number.")

input_choice = input("Choose conversion type \n(1 for Octal to Hexadecimal, 2 for Hexadecimal to Octal):\n ")
if input_choice == "1":
    octo_hex()
elif input_choice == "2":
    hex_octo()