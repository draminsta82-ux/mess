#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Консольный мессенджер через TCP (альтернатива Bluetooth)
Работает в локальной сети для тестирования функциональности
"""

import socket
import threading
import time
import sys
import os
from datetime import datetime

class TCPMessenger:
    def __init__(self):
        self.server_socket = None
        self.client_socket = None
        self.connected = False
        self.running = False
        self.username = "User"
        self.host = "localhost"
        self.port = 12345
        
    def get_local_ip(self):
        """Получить локальный IP адрес"""
        try:
            # Создаем временное соединение для определения IP
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except:
            return "127.0.0.1"
    
    def start_server(self, port=12345):
        """Запуск сервера для входящих соединений"""
        try:
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            
            local_ip = self.get_local_ip()
            self.server_socket.bind((local_ip, port))
            self.server_socket.listen(1)
            
            print(f"🔄 Сервер запущен на {local_ip}:{port}")
            print("⏳ Ожидание подключения...")
            print(f"💡 Другой пользователь должен подключиться к: {local_ip}")
            
            client_socket, address = self.server_socket.accept()
            print(f"✅ Подключение установлено с {address[0]}:{address[1]}")
            
            self.client_socket = client_socket
            self.connected = True
            self.running = True
            
            # Запуск потока для получения сообщений
            receive_thread = threading.Thread(target=self.receive_messages)
            receive_thread.daemon = True
            receive_thread.start()
            
            return True
            
        except Exception as e:
            print(f"❌ Ошибка запуска сервера: {e}")
            return False
    
    def connect_to_server(self, host, port=12345):
        """Подключение к серверу"""
        try:
            print(f"🔄 Подключение к {host}:{port}...")
            
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client_socket.connect((host, port))
            
            print(f"✅ Подключение к {host}:{port} установлено")
            self.connected = True
            self.running = True
            
            # Запуск потока для получения сообщений
            receive_thread = threading.Thread(target=self.receive_messages)
            receive_thread.daemon = True
            receive_thread.start()
            
            return True
            
        except Exception as e:
            print(f"❌ Ошибка подключения: {e}")
            return False
    
    def receive_messages(self):
        """Получение сообщений в отдельном потоке"""
        while self.running and self.connected:
            try:
                data = self.client_socket.recv(1024)
                if data:
                    message = data.decode('utf-8')
                    timestamp = datetime.now().strftime("%H:%M:%S")
                    print(f"\n📨 [{timestamp}] Собеседник: {message}")
                    print("💬 Ваше сообщение: ", end="", flush=True)
                else:
                    break
            except Exception as e:
                if self.running:
                    print(f"\n❌ Ошибка получения сообщения: {e}")
                break
        
        self.connected = False
    
    def send_message(self, message):
        """Отправка сообщения"""
        if not self.connected or not self.client_socket:
            print("❌ Нет активного соединения")
            return False
        
        try:
            self.client_socket.send(message.encode('utf-8'))
            return True
        except Exception as e:
            print(f"❌ Ошибка отправки сообщения: {e}")
            return False
    
    def disconnect(self):
        """Отключение"""
        self.running = False
        self.connected = False
        
        if self.client_socket:
            try:
                self.client_socket.close()
            except:
                pass
        
        if self.server_socket:
            try:
                self.server_socket.close()
            except:
                pass
        
        print("🔌 Соединение закрыто")
    
    def chat_loop(self):
        """Основной цикл чата"""
        print("\n💬 Чат начат! Введите сообщения (или 'quit' для выхода)")
        print("=" * 50)
        
        try:
            while self.running and self.connected:
                message = input("💬 Ваше сообщение: ")
                
                if message.lower() in ['quit', 'exit', 'выход']:
                    break
                
                if message.strip():
                    if self.send_message(message):
                        timestamp = datetime.now().strftime("%H:%M:%S")
                        print(f"✅ [{timestamp}] Отправлено")
                
        except KeyboardInterrupt:
            print("\n🛑 Прерывание пользователем")
        except Exception as e:
            print(f"❌ Ошибка в чате: {e}")
        
        self.disconnect()

def main():
    """Главная функция"""
    print("💬 TCP Мессенджер (альтернатива Bluetooth)")
    print("=" * 40)
    
    messenger = TCPMessenger()
    
    try:
        while True:
            print("\nВыберите действие:")
            print("1. 🔄 Запустить сервер (ожидать подключения)")
            print("2. 🔗 Подключиться к серверу")
            print("3. ❌ Выход")
            
            choice = input("\nВаш выбор (1-3): ").strip()
            
            if choice == '1':
                if messenger.start_server():
                    messenger.chat_loop()
            
            elif choice == '2':
                host = input("Введите IP адрес сервера (или Enter для localhost): ").strip()
                if not host:
                    host = "localhost"
                
                try:
                    port = input("Введите порт (или Enter для 12345): ").strip()
                    if not port:
                        port = 12345
                    else:
                        port = int(port)
                    
                    if messenger.connect_to_server(host, port):
                        messenger.chat_loop()
                except ValueError:
                    print("❌ Неверный формат порта")
                except KeyboardInterrupt:
                    print("\n🛑 Операция отменена")
            
            elif choice == '3':
                print("👋 До свидания!")
                break
            
            else:
                print("❌ Неверный выбор")
    
    except KeyboardInterrupt:
        print("\n🛑 Программа завершена")
    
    finally:
        messenger.disconnect()

if __name__ == "__main__":
    main()
