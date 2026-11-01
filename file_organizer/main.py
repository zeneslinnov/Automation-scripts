import os
import shutil

def classify_extension(fname):
    categories = {
        ".jpg" : "Images",
        ".png" : "Images",
        ".jpeg" : "Images",
        ".pdf" : "Documents",
        ".doc" : "Documents",
        ".xls" : "Documents",
        ".xlsx" : "Documents",
        ".xlsm" : "Documents",
        ".txt" : "Documents",
        ".mp3" : "Audio",
        ".mp4" : "Videos",
        ".mov" : "Videos",
        ".py" : "Python",
        ".cpp" : "C++",
    }
    
    name, ext = os.path.splitext(fname)
    
    group = categories.get(ext.lower())
    
    if group == None:
        group = "Others"
    
    return group

def classify_entry(t_directory, entries):
    sorted_entry = {}
    
    for entry in entries:
        fullpath = os.path.join(t_directory, entry)
        if os.path.isfile(fullpath):
            category = classify_extension(entry)
            sorted_entry[entry] = category
    
    return sorted_entry

def create_category_folders(t_directory, classified_entries):
    unique_category = set(classified_entries.values())
    
    for folder_name in unique_category:
        folder_path = os.path.join(t_directory, folder_name)
        os.makedirs(folder_path, exist_ok = True)

def move_files(t_directory, classified_entry):
    for key, value in classified_entry.items():
        #declaration
        counter = 1
        source = os.path.join(t_directory, key)
        dest = os.path.join(t_directory, value, key)
        name, ext = os.path.splitext(key)
        
        while os.path.exists(dest):
            new_name = f"{name}_{counter}{ext}"
            dest = os.path.join(t_directory, value, new_name)
            counter += 1
        try:
            shutil.move(source, dest)
        except OSError as e:
            print(f"An error occured when trying to move {source} to {dest}\n")
            print(f"Error: {e}")
    
def main():
    choice = input("Do you want to sort your files? (y/n): ")
    
    if choice.lower().strip() == "y":
        directory = input("\nPut your target directory here: ")
        
        if(os.path.isdir(directory)):
            dir_contents = os.listdir(directory)
        
            arranged_entry = classify_entry(directory, dir_contents)
        
            create_category_folders(directory, arranged_entry)
        
            move_files(directory, arranged_entry)
        
            print("\nFinished sorting.")
    
        else:
            print("\nDirectory not found.")
    else:
        print("Sorting canceled.")

main()
