import tkinter
from fns import main

root = tkinter.Tk()

root.title('Magic helper')
root.geometry('420x240')
tkinter.Label(root).pack()
tkinter.Button(root,
               text = 'МАГИЯ',
               font = 'Arial 18',
               bg = 'light grey',
               fg = 'magenta',
               width = 24,
               justify='center',
               command = main
               ).pack()
tkinter.Label(root).pack()

tkinter.Label(text   = """Скопируйте в буфер обмена
сообщение с заказом из Max и нажмите кнопочку!
Теперь в буфере обмена готовый фрагмент
для вставки в Эксель!""",
              #fg      = 'blue',
              justify = 'left',
              height  = 50,
              width   = 240,
              font    = 'Arial 12').pack()


root.mainloop()