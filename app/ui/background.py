"""Ejecución de tareas en segundo plano."""
import queue
import threading


class BackgroundRunner:
    """Ejecuta tareas en otro hilo sin bloquear la ventana.
    Tkinter solo se puede usar desde su propio hilo, así que las tareas
    actualizan la interfaz con ui()."""

    def __init__(self, root, on_error, on_finish):
        """on_error(error) y on_finish() se llaman en el hilo de la ventana."""
        self.root = root
        self.on_error = on_error
        self.on_finish = on_finish
        self.events = queue.Queue()
        root.after(100, self._process_events)

    def ui(self, func, *args):
        """Ejecuta func(*args) en el hilo de la ventana."""
        self.events.put(lambda: func(*args))

    def run(self, task, *args):
        """Ejecuta task(*args) en otro hilo."""
        threading.Thread(target=self._worker, args=(task, args), daemon=True).start()

    def _worker(self, task, args):
        """Ejecuta la tarea y avisa a la ventana si falla y al terminar."""
        try:
            task(*args)
        except Exception as error:
            self.ui(self.on_error, error)
        finally:
            self.ui(self.on_finish)

    def _process_events(self):
        """Ejecuta las llamadas pendientes. Se repite cada 100 ms."""
        while not self.events.empty():
            self.events.get()()
        self.root.after(100, self._process_events)
