import tkinter as tk
from tkinter import ttk, messagebox
import psutil

class TaskManager(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Mini Task Manager")
        self.geometry("760x500")
        self.minsize(620, 380)

        # Yuqori panel: umumiy CPU va RAM ko'rsatkichlari
        top_frame = ttk.Frame(self, padding=(12, 10))
        top_frame.pack(fill=tk.X)

        self.cpu_label = ttk.Label(top_frame, text="CPU: 0.0%", font=("Segoe UI", 11, "bold"))
        self.cpu_label.pack(side=tk.LEFT, padx=(0, 20))

        self.ram_label = ttk.Label(top_frame, text="RAM: 0.0%", font=("Segoe UI", 11, "bold"))
        self.ram_label.pack(side=tk.LEFT)

        self.count_label = ttk.Label(top_frame, text="Jarayonlar: 0", font=("Segoe UI", 10))
        self.count_label.pack(side=tk.RIGHT)

        # Markaziy jadval (Processes)
        table_frame = ttk.Frame(self, padding=(12, 0))
        table_frame.pack(fill=tk.BOTH, expand=True)

        columns = ("pid", "name", "cpu", "memory")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="browse")

        self.tree.heading("pid", text="PID")
        self.tree.heading("name", text="Jarayon nomi")
        self.tree.heading("cpu", text="CPU (%)")
        self.tree.heading("memory", text="Xotira (MB)")

        self.tree.column("pid", width=80, anchor=tk.CENTER)
        self.tree.column("name", width=340, anchor=tk.W)
        self.tree.column("cpu", width=110, anchor=tk.E)
        self.tree.column("memory", width=130, anchor=tk.E)

        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Pastki panel: Jarayonni tugatish tugmasi
        bottom_frame = ttk.Frame(self, padding=(12, 10))
        bottom_frame.pack(fill=tk.X)

        self.end_btn = ttk.Button(bottom_frame, text="Jarayonni tugatish", command=self.kill_selected_process)
        self.end_btn.pack(side=tk.RIGHT)

        self.status_label = ttk.Label(bottom_frame, text="Ro'yxat har 2 soniyada yangilanadi", foreground="gray")
        self.status_label.pack(side=tk.LEFT)

        # Dastlabki CPU hisoblashni ishga tushirish
        psutil.cpu_percent(interval=None)
        self.update_processes()

    def update_processes(self):
        # Yangilanish vaqtida tanlangan qatorning PID raqamini eslab qolish
        selected = self.tree.selection()
        selected_pid = None
        if selected:
            values = self.tree.item(selected[0], "values")
            if values:
                selected_pid = str(values[0])

        # Umumiy CPU va RAM foizini yangilash
        total_cpu = psutil.cpu_percent(interval=None)
        ram = psutil.virtual_memory()
        ram_used_gb = ram.used / (1024 ** 3)
        ram_total_gb = ram.total / (1024 ** 3)

        self.cpu_label.config(text=f"CPU: {total_cpu:.1f}%")
        self.ram_label.config(text=f"RAM: {ram.percent:.1f}% ({ram_used_gb:.1f} / {ram_total_gb:.1f} GB)")

        # Jarayonlar ro'yxatini yig'ish
        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_info']):
            try:
                info = proc.info
                pid = info['pid']
                name = info['name'] or "Noma'lum"
                cpu = info['cpu_percent'] or 0.0
                mem_info = info['memory_info']
                mem_mb = (mem_info.rss / (1024 * 1024)) if mem_info else 0.0
                processes.append((pid, name, cpu, mem_mb))
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue

        # Xotira (MB) bo'yicha kamayish tartibida saralash
        processes.sort(key=lambda x: x[3], reverse=True)
        self.count_label.config(text=f"Jarayonlar: {len(processes)}")

        # Jadvalni tozalab, qayta to'ldirish
        self.tree.delete(*self.tree.get_children())
        item_to_reselect = None

        for pid, name, cpu, mem_mb in processes:
            item_id = self.tree.insert("", tk.END, values=(pid, name, f"{cpu:.1f}", f"{mem_mb:.1f}"))
            if selected_pid and str(pid) == selected_pid:
                item_to_reselect = item_id

        # Tanlangan qatorni qayta belgilab qo'yish
        if item_to_reselect:
            self.tree.selection_set(item_to_reselect)

        # Har 2000 ms (2 soniya) da qayta chaqirish
        self.after(2000, self.update_processes)

    def kill_selected_process(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Ogohlantirish", "Iltimos, avval jadvaldan jarayonni tanlang.")
            return

        pid, name, _, _ = self.tree.item(selected[0], "values")
        pid = int(pid)

        confirm = messagebox.askyesno(
            "Tasdiqlash",
            f"'{name}' (PID: {pid}) jarayonini rostdan ham tugatmoqchimisiz?\n\n"
            "Eslatma: Tizim jarayonlarini tugatish kompyuter ishiga zarar yetkazishi mumkin."
        )
        if not confirm:
            return

        try:
            proc = psutil.Process(pid)
            proc.terminate()
            self.status_label.config(text=f"'{name}' (PID: {pid}) tugatildi.")
        except psutil.NoSuchProcess:
            messagebox.showinfo("Ma'lumot", "Bu jarayon allaqachon yopilgan.")
        except psutil.AccessDenied:
            messagebox.showerror("Xatolik", f"'{name}' jarayonini tugatish uchun ruxsat (Administrator huquqi) yo'q.")
        except Exception as e:
            messagebox.showerror("Xatolik", f"Jarayonni tugatishda xatolik: {e}")

if __name__ == "__main__":
    app = TaskManager()
    app.mainloop()