# ---------------- Enhanced Number Snake Generator with PDF/JPG Export ----------------
import tkinter as tk
from tkinter import messagebox, filedialog
import random
import operator
import ttkbootstrap as tb
from ttkbootstrap.constants import *
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

class NumberSnake:
    APP_NAME = "Number Snake Generator"
    APP_VERSION = "1.0"

    OPERATORS = {"+": operator.add, "-": operator.sub, "*": operator.mul, "/": operator.floordiv}

    def __init__(self):
        self.root = tk.Tk()
        tb.Style(theme="darkly")
        self.root.title(f"{self.APP_NAME} v{self.APP_VERSION}")
        self.root.geometry("1100x680")

        self.difficulty_var = tk.StringVar(value="Easy")
        self.num_puzzles_var = tk.IntVar(value=1)
        self.grid_numbers = []
        self.grid_ops = []
        self.solution_path = []
        self.target_number = None
        self.rows = self.cols = 0
        self.grid_frame = None
        self.solution_text = None
        self._build_ui()

    # ---------- UI ----------
    def _build_ui(self):
        tb.Label(self.root, text=self.APP_NAME, font=("Segoe UI", 22, "bold")).pack(pady=(10,2))
        tb.Label(self.root, text="Follow the path of numbers and solve the operations!", font=("Segoe UI", 10, "italic"), foreground="#9ca3af").pack(pady=(0,10))

        opts = tb.Labelframe(self.root, text="Options", padding=10)
        opts.pack(fill="x", padx=10, pady=6)
        tb.Label(opts, text="Difficulty:").pack(side="left", padx=10)
        tb.Combobox(opts, values=["Easy","Medium","Hard"], textvariable=self.difficulty_var, width=10).pack(side="left", padx=5)
        tb.Label(opts, text="Number of Puzzles:").pack(side="left", padx=10)
        tb.Spinbox(opts, from_=1, to=20, textvariable=self.num_puzzles_var, width=5).pack(side="left", padx=5)

        ctrl = tb.Frame(self.root)
        ctrl.pack(fill="x", padx=10, pady=10)

        tb.Button(ctrl, text="🧩 Generate Single Puzzle", bootstyle="success", command=self.generate_single_puzzle).pack(side="left", padx=6)
        tb.Button(ctrl, text="📄 Multiple Puzzles (Combined PDF)", bootstyle="warning", command=self.generate_multiple_combined_pdf).pack(side="left", padx=6)
        tb.Button(ctrl, text="📂 Multiple Puzzles (Separate PDFs)", bootstyle="info", command=self.generate_multiple_separate_pdfs).pack(side="left", padx=6)
        tb.Button(ctrl, text="🖼 Multiple Puzzles (Separate JPGs)", bootstyle="secondary", command=self.generate_multiple_jpgs).pack(side="left", padx=6)
        tb.Button(ctrl, text="🧹 Clear", bootstyle="secondary", command=self.clear_all).pack(side="left", padx=6)
        tb.Button(ctrl, text="ℹ About", bootstyle="info-outline", command=self.show_about).pack(side="right", padx=4)

        self.grid_frame = tb.Labelframe(self.root, text="Puzzle Grid", padding=10)
        self.grid_frame.pack(fill="x", padx=10, pady=6)

        sol_frame = tb.Labelframe(self.root, text="Solution", padding=10)
        sol_frame.pack(fill="both", expand=True, padx=10, pady=6)

        self.solution_text = tk.Text(sol_frame, height=10, font=("Consolas", 12))
        self.solution_text.pack(fill="both", expand=True)

    # ---------- Puzzle Generation ----------
    def create_puzzle_data(self):
        diff = self.difficulty_var.get()
        self.rows, self.cols = (3,3) if diff=="Easy" else (4,4) if diff=="Medium" else (5,5)
        self.solution_path = []

        # Generate a snake path through the grid
        visited = [[False]*self.cols for _ in range(self.rows)]
        r, c = 0, 0
        self.solution_path.append((r,c))
        visited[r][c] = True

        moves = [(0,1),(1,0),(0,-1),(-1,0)]  # right, down, left, up
        while len(self.solution_path) < self.rows * self.cols:
            random.shuffle(moves)
            for dr, dc in moves:
                nr, nc = r+dr, c+dc
                if 0<=nr<self.rows and 0<=nc<self.cols and not visited[nr][nc]:
                    r, c = nr, nc
                    self.solution_path.append((r,c))
                    visited[r][c] = True
                    break
            else:
                break  # dead-end

        # Fill numbers and operations
        numbers = [[0]*self.cols for _ in range(self.rows)]
        ops = [[None]*self.cols for _ in range(self.rows)]
        current = random.randint(1,9)
        numbers[self.solution_path[0][0]][self.solution_path[0][1]] = current
        steps = [f"Start: {current}"]

        for r,c in self.solution_path[1:]:
            valid=False
            while not valid:
                op = random.choice(list(self.OPERATORS.keys()))
                num = random.randint(1,9)
                try:
                    if op=="/" and current%num!=0: continue
                    if op=="-" and current-num<=0: continue
                    next_val = self.OPERATORS[op](current,num)
                    valid=True
                except: continue
            ops[r][c] = op
            numbers[r][c] = num
            steps.append(f"{current} {op} {num} = {next_val}")
            current = next_val

        self.grid_numbers = numbers
        self.grid_ops = ops
        self.target_number = current
        return numbers, ops, self.solution_path, steps

    def create_puzzle(self):
        self.create_puzzle_data()

    # ---------- Display ----------
    def display_grid(self):
        for w in self.grid_frame.winfo_children(): w.destroy()
        for r in range(self.rows):
            for c in range(self.cols):
                n = self.grid_numbers[r][c]
                op = self.grid_ops[r][c]
                text = str(n) if op is None else f"{op}{n}"
                bg = "#4caf50" if (r,c) in self.solution_path else "#222222"
                if (r,c)==self.solution_path[0]: text="▶ "+text
                if (r,c)==self.solution_path[-1]: text=text+" ⬇"
                lbl = tb.Label(self.grid_frame,text=text,font=("Segoe UI",16,"bold"),width=5,relief="ridge",anchor="center",background=bg,foreground="white")
                lbl.grid(row=r,column=c,padx=3,pady=3)
        target_lbl = tb.Label(self.grid_frame,text=f"Target: {self.target_number}",font=("Segoe UI",16,"bold"),foreground="#f9c74f")
        target_lbl.grid(row=self.rows,column=0,columnspan=self.cols,pady=10)

    def show_solution(self):
        self.solution_text.delete("1.0", tk.END)
        if not self.grid_numbers:
            self.create_puzzle()
        numbers = self.grid_numbers
        ops = self.grid_ops
        path = self.solution_path
        steps = []
        current = numbers[path[0][0]][path[0][1]]
        steps.append(f"Start: {current}")
        for r, c in path[1:]:
            op = ops[r][c]
            num = numbers[r][c]
            next_val = self.OPERATORS[op](current, num)
            steps.append(f"{current} {op} {num} = {next_val}")
            current = next_val
        self.solution_text.insert(tk.END, "\n".join(steps))

    def clear_all(self):
        for w in self.grid_frame.winfo_children(): w.destroy()
        self.solution_text.delete("1.0",tk.END)
        self.grid_numbers=[]
        self.grid_ops=[]
        self.solution_path=[]
        self.target_number=None
        self.rows=self.cols=0

    # ---------------- PDF/JPG Export Methods ----------------
    def _draw_grid_pdf(self, c, numbers, ops, path_cells, start_cell, end_cell, y_start=700, cell_size=40):
        x_start = 50
        y = y_start
        for r in range(self.rows):
            x = x_start
            for c_idx in range(self.cols):
                text = str(numbers[r][c_idx]) if ops[r][c_idx] is None else f"{ops[r][c_idx]}{numbers[r][c_idx]}"
                if (r, c_idx) in path_cells:
                    c.setFillColorRGB(0.3, 0.8, 0.3)
                    c.rect(x, y - cell_size, cell_size, cell_size, fill=True, stroke=True)
                else:
                    c.setFillColorRGB(1,1,1)
                    c.rect(x, y - cell_size, cell_size, cell_size, fill=False, stroke=True)
                c.setFillColorRGB(0,0,0)
                if (r, c_idx) == start_cell: text = "▶ " + text
                if (r, c_idx) == end_cell: text = text + " ⬇"
                c.drawCentredString(x + cell_size/2, y - cell_size/2, text)
                x += cell_size + 5
            y -= cell_size + 5
        return y

    def _draw_grid_jpg(self, draw, numbers, ops, path_cells, start_cell, end_cell, y_start=20, cell_size=50):
        x_start = 20
        y = y_start
        font_path = "arial.ttf"
        try:
            font_nums = ImageFont.truetype(font_path, 24)
        except:
            font_nums = ImageFont.load_default()
        for r in range(self.rows):
            x = x_start
            for c_idx in range(self.cols):
                text = str(numbers[r][c_idx]) if ops[r][c_idx] is None else f"{ops[r][c_idx]}{numbers[r][c_idx]}"
                if (r, c_idx) in path_cells:
                    draw.rectangle([x, y, x + cell_size, y + cell_size], fill=(76,175,80))
                else:
                    draw.rectangle([x, y, x + cell_size, y + cell_size], outline="white", width=2)
                if (r, c_idx) == start_cell: text = "▶ " + text
                if (r, c_idx) == end_cell: text = text + " ⬇"
                bbox = font_nums.getbbox(text)
                w = bbox[2] - bbox[0]
                h = bbox[3] - bbox[1]
                draw.text((x + (cell_size-w)/2, y + (cell_size-h)/2), text, fill="white", font=font_nums)
                x += cell_size + 10
            y += cell_size + 10
        return y

    def generate_multiple_separate_pdfs(self):
        n = self.num_puzzles_var.get()
        if n < 1: return
        folder = filedialog.askdirectory()
        if not folder: return
        folder = Path(folder)
        width, height = A4
        for idx in range(1, n+1):
            numbers, ops, path_cells, steps = self.create_puzzle_data()
            c = canvas.Canvas(str(folder / f"NumberSnake_{idx}.pdf"), pagesize=A4)
            y_start = height - 50
            c.setFont("Helvetica-Bold", 20)
            c.drawString(50, y_start, f"{self.APP_NAME} Puzzle {idx}")
            y_start -= 40
            c.setFont("Helvetica",16)
            c.drawString(50, y_start, f"Difficulty: {self.difficulty_var.get()}")
            y_start -= 30
            y_start = self._draw_grid_pdf(c, numbers, ops, path_cells, path_cells[0], path_cells[-1], y_start=y_start, cell_size=40)
            y_start -= 10
            c.setFont("Helvetica-Bold",16)
            c.drawString(50, y_start, f"Target: {self.target_number}")
            y_start -= 30
            c.setFont("Helvetica",14)
            c.drawString(50, y_start, "Solution:")
            y_start -= 20
            for step in steps:
                c.drawString(60, y_start, step)
                y_start -= 18
                if y_start < 50:
                    c.showPage()
                    y_start = height - 50
            c.showPage()
            c.save()
        messagebox.showinfo("Export PDFs", f"{n} separate PDFs exported to {folder}")

    def generate_multiple_combined_pdf(self):
        n = self.num_puzzles_var.get()
        if n < 1: return
        path = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF files","*.pdf")])
        if not path: return
        c = canvas.Canvas(path, pagesize=A4)
        width, height = A4
        for idx in range(1,n+1):
            numbers, ops, path_cells, steps = self.create_puzzle_data()
            y_start = height - 50
            c.setFont("Helvetica-Bold",20)
            c.drawString(50, y_start, f"{self.APP_NAME} Puzzle {idx}")
            y_start -= 40
            c.setFont("Helvetica",16)
            c.drawString(50, y_start, f"Difficulty: {self.difficulty_var.get()}")
            y_start -= 30
            y_start = self._draw_grid_pdf(c, numbers, ops, path_cells, path_cells[0], path_cells[-1], y_start=y_start, cell_size=40)
            y_start -= 10
            c.setFont("Helvetica-Bold",16)
            c.drawString(50, y_start, f"Target: {self.target_number}")
            y_start -= 30
            c.setFont("Helvetica",14)
            c.drawString(50, y_start, "Solution:")
            y_start -= 20
            for step in steps:
                c.drawString(60, y_start, step)
                y_start -= 18
                if y_start < 50:
                    c.showPage()
                    y_start = height - 50
            c.showPage()
        c.save()
        messagebox.showinfo("Export PDF", f"Combined PDF exported to {path}")

    def generate_multiple_jpgs(self):
        n = self.num_puzzles_var.get()
        if n < 1: return
        folder = filedialog.askdirectory()
        if not folder: return
        folder = Path(folder)
        font_path = "arial.ttf"
        cell_size = 60
        line_height = 24
        spacing_between_sections = 40
        margin = 20
        img_width = 900
        for idx in range(1,n+1):
            numbers, ops, path_cells, steps = self.create_puzzle_data()
            grid_height = self.rows*(cell_size+10)
            steps_height = len(steps)*line_height
            img_height = 45+50+grid_height+10+50+line_height+steps_height+spacing_between_sections+margin*2
            img = Image.new("RGB",(img_width,img_height),(34,34,34))
            draw = ImageDraw.Draw(img)
            try:
                font_title = ImageFont.truetype(font_path,28)
                font_step = ImageFont.truetype(font_path,18)
            except:
                font_title = font_step = ImageFont.load_default()
            y = margin
            draw.text((margin,y),f"{self.APP_NAME} Puzzle {idx}", fill="white", font=font_title)
            y += 45
            draw.text((margin,y),f"Difficulty: {self.difficulty_var.get()}", fill="white", font=font_title)
            y += 50
            grid_width = self.cols*(cell_size+15)-15
            x_start = (img_width-grid_width)//2
            self._draw_grid_jpg(draw,numbers,ops,path_cells,path_cells[0],path_cells[-1],y_start=y)
            y += grid_height + 10
            draw.text((margin,y), f"Target: {self.target_number}", fill=(249,199,79), font=font_title)
            y += spacing_between_sections
            draw.text((margin,y),"Solution:",fill="white",font=font_title)
            y += line_height + 10
            for step in steps:
                while len(step) > 40:
                    split_at = step.rfind(" ",0,40)
                    if split_at==-1: split_at=40
                    draw.text((margin+20,y),step[:split_at],fill="white",font=font_step)
                    step = step[split_at:].strip()
                    y += line_height
                if step:
                    draw.text((margin+20,y),step,fill="white",font=font_step)
                    y += line_height
            img.save(folder/f"NumberSnake_{idx}.jpg")
        messagebox.showinfo("Export JPGs", f"{n} separate JPGs exported to {folder}")

    # ---------- About ----------
    def show_about(self):
        messagebox.showinfo(
            f"About {self.APP_NAME}",
            f"{self.APP_NAME} v{self.APP_VERSION}\n\n"
            f"{self.APP_NAME} is an educational puzzle generator designed to help students "
            "practice arithmetic, logic, and problem-solving skills through Number Snake and Tree puzzles. "
            "It creates step-by-step solvable puzzles, supports multiple difficulty levels, and produces "
            "print-ready PDFs and JPGs for classroom or home use.\n\n"

            "Key Features:\n"
            "• Automatically generate Number Snake and Tree puzzles\n"
            "• Step-by-step solutions for every puzzle\n"
            "• Visual number grid display for easy understanding\n"
            "• Highlighted solution path and arrows for navigation\n"
            "• Generate single puzzles or multiple puzzles in one PDF or combined JPG\n"
            "• Export options: PDF, JPG, separate or combined worksheets\n"
            "• Customizable grid size, operations, and difficulty\n"
            "• Dark-themed, modern GUI with live preview\n\n"

            "Use Cases:\n"
            "• Classroom exercises and worksheets for students\n"
            "• Homework or extra practice sessions\n"
            "• Math clubs, enrichment programs, or tutoring\n"
            "• Developing arithmetic and logical reasoning skills\n\n"

            "Tips:\n"
            "1. Choose difficulty: Easy (3x3), Medium (4x4), Hard (5x5)\n"
            "2. Set the number of puzzles to generate\n"
            "3. Preview the puzzle grid and solution before exporting\n"
            "4. Export puzzles to PDF or JPG for printing or sharing\n"
            "5. Combine multiple puzzles into one worksheet for convenience\n\n"

            f"{self.APP_NAME} – Make arithmetic practice fun, visual, and organized.\n"
            "Mate Technologies / Website: https://matetools.gumroad.com"
        )

    # ---------- Run ----------
    def generate_single_puzzle(self):
        self.clear_all()
        self.create_puzzle()
        self.display_grid()
        self.show_solution()

    def run(self):
        self.root.mainloop()

# ---------- Main ----------
if __name__=="__main__":
    NumberSnake().run()
