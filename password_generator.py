import string
import random
import sys


def get_character_options():
    """Display available character types and get user selections."""
    print("\n--- Character Types ---")
    print("1. Lowercase letters (a-z)")
    print("2. Uppercase letters (A-Z)")
    print("3. Numbers (0-9)")
    print("4. Special characters (!@#$%^&* etc.)")
    
    characters = ""
    
    if input("\nInclude lowercase letters? (y/n): ").lower() == 'y':
        characters += string.ascii_lowercase
    
    if input("Include uppercase letters? (y/n): ").lower() == 'y':
        characters += string.ascii_uppercase
    
    if input("Include numbers? (y/n): ").lower() == 'y':
        characters += string.digits
    
    if input("Include special characters? (y/n): ").lower() == 'y':
        characters += string.punctuation
    
    return characters


def get_password_length():
    """Get desired password length from user."""
    while True:
        try:
            length = int(input("\nEnter desired password length (8-128): "))
            if 8 <= length <= 128:
                return length
            else:
                print("Please enter a length between 8 and 128.")
        except ValueError:
            print("Please enter a valid number.")


def generate_password(characters, length):
    """Generate a random password."""
    if not characters:
        print("Error: No character types selected. Please select at least one.")
        return None
    
    password = ''.join(random.choice(characters) for _ in range(length))
    return password


def main():
    print("=" * 40)
    print("   Password Generator")
    print("=" * 40)
    
    while True:
        characters = get_character_options()
        
        if not characters:
            print("\nError: You must select at least one character type!")
            continue
        
        length = get_password_length()
        password = generate_password(characters, length)
        
        print(f"\n--- Generated Password ---")
        print(f"Password: {password}")
        print(f"Length: {length}")
        
        if input("\nGenerate another password? (y/n): ").lower() != 'y':
            print("\nThank you for using the Password Generator!")
            break


if __name__ == "__main__":
    main()
