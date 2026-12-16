import socket
import select
import sys
import traceback
from zappy_ai.domain_agent import Agent
from zappy_ai.core_behavior_tree import BTNode


class Orchester():

    def __init__(self, agent: Agent, plan: BTNode):
        self.partial_msg = b''
        self.send_buffer = bytearray()
        self.agent = agent
        self.plan = plan

    def process_input(self, data: bytes):
        if not data:
            return
        self.partial_msg += data
        while True:
            idx = self.partial_msg.find(b'\n')
            if idx == -1:
                break
            line = self.partial_msg[:idx]
            if line.endswith(b'\r'):
                line = line[:-1]
            self.partial_msg = self.partial_msg[idx + 1:]
            self.agent.command(line.decode("utf-8", errors="replace"))
            if self.agent.dead:
                break

    def can_put_into_queue(self):
        return len(self.agent.running_routine) == 0

    def main_loop(self, args):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
                client.settimeout(10.0)
                client.connect((args.h, args.p))
                client.setblocking(False)
                last_food_turn = None
                while not self.agent.dead:
                    if self.agent.starting == 3 and self.can_put_into_queue():
                        self.plan.run(self.agent)
                    message = self.agent.generate_message(args)
                    if len(message) > 0:
                        print(f"sending message: {message}")
                        self.send_buffer.extend((message + '\n').encode("utf-8"))
                    wlist = [client] if self.send_buffer else []
                    readable, writable, _ = select.select([client], wlist, [], 0.01)
                    if readable:
                        try:
                            data = client.recv(4096)
                        except BlockingIOError:
                            data = b""
                        else:
                            if not data:
                                break
                        self.process_input(data)
                        if self.agent.dead:
                            break
                    if writable and self.send_buffer:
                        try:
                            sent = client.send(self.send_buffer)
                        except BlockingIOError:
                            sent = 0
                        if sent > 0:
                            del self.send_buffer[:sent]
                    if self.agent.turn != last_food_turn:
                        self.agent.food_update()
                        last_food_turn = self.agent.turn
        except (ConnectionRefusedError, TimeoutError, socket.timeout):
            print("Server is down. Unable to connect.")
            sys.exit(1)
        except Exception:
            traceback.print_exc()
            sys.exit(1)
