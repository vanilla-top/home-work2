import os
import shutil
from tkinter import *
from tkinter import messagebox, filedialog, simpledialog
import tkinter.ttk as ttk

class SimpleFileManager:
    def __init__(self, root):
        self.root = root
        self.root.title("Простейший файловый менеджер")
        self.root.geometry("600x400")
        
        self.current_dir = os.getcwd()
        
        self.create_widgets()
        self.refresh_file_list()
    
    def create_widgets(self):
        top_frame = Frame(self.root)
        top_frame.pack(fill=X, padx=5, pady=5)
        
        Label(top_frame, text="Текущая папка:").pack(side=LEFT)
        self.path_label = Label(top_frame, text=self.current_dir, fg="blue")
        self.path_label.pack(side=LEFT, padx=5)
        
        Button(top_frame, text="Обновить", command=self.refresh_file_list).pack(side=RIGHT)
        
        btn_frame = Frame(self.root)
        btn_frame.pack(fill=X, padx=5, pady=5)
        
        buttons = [
            ("Создать файл", self.create_file),
            ("Создать папку", self.create_folder),
            ("Удалить", self.delete_item),
            ("Выход", self.exit_app)
        ]
        
        for text, command in buttons:
            Button(btn_frame, text=text, command=command, width=15).pack(side=LEFT, padx=2)
        
        list_frame = Frame(self.root)
        list_frame.pack(fill=BOTH, expand=True, padx=5, pady=5)
        
        columns = ("Тип", "Имя", "Размер", "Дата изменения")
        self.file_tree = ttk.Treeview(list_frame, columns=columns, show="tree headings")
        
        self.file_tree.heading("Тип", text="Тип")
        self.file_tree.heading("Имя", text="Имя")
        self.file_tree.heading("Размер", text="Размер")
        self.file_tree.heading("Дата изменения", text="Дата изменения")
        
        self.file_tree.column("Тип", width=50)
        self.file_tree.column("Имя", width=200)
        self.file_tree.column("Размер", width=80)
        self.file_tree.column("Дата изменения", width=150)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=VERTICAL, command=self.file_tree.yview)
        self.file_tree.configure(yscrollcommand=scrollbar.set)
        
        self.file_tree.pack(side=LEFT, fill=BOTH, expand=True)
        scrollbar.pack(side=RIGHT, fill=Y)
        
        self.file_tree.bind("<Double-1>", self.on_double_click)
    
    def refresh_file_list(self):
        """Обновление списка файлов"""
        try:
            for item in self.file_tree.get_children():
                self.file_tree.delete(item)
            
            if self.current_dir != os.path.dirname(self.current_dir):
                self.file_tree.insert("", "0", values=("📁", "..", "", ""))
            
            items = os.listdir(self.current_dir)
            
            dirs = []
            files = []
            
            for item in items:
                full_path = os.path.join(self.current_dir, item)
                try:
                    if os.path.isdir(full_path):
                        dirs.append(item)
                    else:
                        files.append(item)
                except Exception:
                    files.append(item)
            
            for dir_name in sorted(dirs):
                full_path = os.path.join(self.current_dir, dir_name)
                try:
                    mod_time = os.path.getmtime(full_path)
                    mod_time_str = self.format_time(mod_time)
                except Exception:
                    mod_time_str = "Неизвестно"
                
                self.file_tree.insert("", "end", values=("📁", dir_name, "", mod_time_str))
            
            for file_name in sorted(files):
                full_path = os.path.join(self.current_dir, file_name)
                try:
                    size = os.path.getsize(full_path)
                    size_str = self.format_size(size)
                    mod_time = os.path.getmtime(full_path)
                    mod_time_str = self.format_time(mod_time)
                except Exception:
                    size_str = "Неизвестно"
                    mod_time_str = "Неизвестно"
                
                self.file_tree.insert("", "end", values=("📄", file_name, size_str, mod_time_str))
            
            self.path_label.config(text=self.current_dir)
            
        except PermissionError:
            messagebox.showerror("Ошибка", f"Нет прав доступа к папке {self.current_dir}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось обновить список файлов: {str(e)}")
    
    def format_size(self, size):
        """Форматирование размера файла"""
        try:
            for unit in ['Б', 'КБ', 'МБ', 'ГБ']:
                if size < 1024.0:
                    return f"{size:.1f} {unit}"
                size /= 1024.0
            return f"{size:.1f} ТБ"
        except Exception:
            return "0 Б"
    
    def format_time(self, timestamp):
        """Форматирование времени"""
        try:
            from datetime import datetime
            return datetime.fromtimestamp(timestamp).strftime("%d.%m.%Y %H:%M")
        except Exception:
            return "Неизвестно"
    
    def on_double_click(self, event):
        """Обработка двойного клика"""
        try:
            selection = self.file_tree.selection()
            if not selection:
                return
            
            item = selection[0]
            values = self.file_tree.item(item, "values")
            
            if values[1] == "..":
                parent_dir = os.path.dirname(self.current_dir)
                if parent_dir != self.current_dir:
                    self.current_dir = parent_dir
                    self.refresh_file_list()
            elif values[0] == "📁":
                new_dir = os.path.join(self.current_dir, values[1])
                if os.path.isdir(new_dir):
                    try:
                        os.chdir(new_dir)
                        self.current_dir = new_dir
                        self.refresh_file_list()
                    except PermissionError:
                        messagebox.showerror("Ошибка", "Нет прав доступа к этой папке")
                    except Exception as e:
                        messagebox.showerror("Ошибка", f"Не удалось открыть папку: {str(e)}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось выполнить действие: {str(e)}")
    
    def create_file(self):
        """Создание нового файла"""
        try:
            file_name = simpledialog.askstring("Создание файла", 
                                              "Введите имя файла (с расширением):",
                                              parent=self.root)
            
            if file_name:
                file_path = os.path.join(self.current_dir, file_name)
                
                if os.path.exists(file_path):
                    messagebox.showerror("Ошибка", f"Файл {file_name} уже существует")
                    return
                
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write("")
                
                messagebox.showinfo("Успех", f"Файл {file_name} создан")
                self.refresh_file_list()
                
        except PermissionError:
            messagebox.showerror("Ошибка", "Нет прав для создания файла в этой папке")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось создать файл: {str(e)}")
    
    def create_folder(self):
        """Создание новой папки"""
        try:
            folder_name = simpledialog.askstring("Создание папки", 
                                                "Введите имя папки:",
                                                parent=self.root)
            
            if folder_name:
                folder_path = os.path.join(self.current_dir, folder_name)
                
                if os.path.exists(folder_path):
                    messagebox.showerror("Ошибка", f"Папка {folder_name} уже существует")
                    return
                
                os.mkdir(folder_path)
                messagebox.showinfo("Успех", f"Папка {folder_name} создана")
                self.refresh_file_list()
                
        except PermissionError:
            messagebox.showerror("Ошибка", "Нет прав для создания папки в этой директории")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось создать папку: {str(e)}")
    
    def delete_item(self):
        """Удаление файла или папки"""
        try:
            selection = self.file_tree.selection()
            if not selection:
                messagebox.showwarning("Предупреждение", "Выберите файл или папку для удаления")
                return
            
            item = selection[0]
            values = self.file_tree.item(item, "values")
            
            if values[1] == "..":
                messagebox.showwarning("Предупреждение", "Нельзя удалить родительскую папку")
                return
            
            item_name = values[1]
            item_path = os.path.join(self.current_dir, item_name)
            
            confirm = messagebox.askyesno("Подтверждение", 
                                        f"Вы уверены, что хотите удалить '{item_name}'?")
            
            if confirm:
                if os.path.isdir(item_path):
                    shutil.rmtree(item_path)
                else:
                    os.remove(item_path) 
                
                messagebox.showinfo("Успех", f"'{item_name}' удален")
                self.refresh_file_list()
                
        except PermissionError:
            messagebox.showerror("Ошибка", "Нет прав для удаления этого элемента")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось удалить элемент: {str(e)}")
    
    def exit_app(self):
        """Выход из приложения"""
        if messagebox.askyesno("Выход", "Вы уверены, что хотите выйти?"):
            self.root.quit()
            self.root.destroy()

def main():
    try:
        root = Tk()
        app = SimpleFileManager(root)
        root.mainloop()
    except Exception as e:
        messagebox.showerror("Критическая ошибка", f"Не удалось запустить приложение: {str(e)}")

if __name__ == "__main__":
    main()