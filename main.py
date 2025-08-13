#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Консольный Bluetooth мессенджер
Поддерживает отправку и получение сообщений через Bluetooth
"""

import bluetooth
import threading
import time
import sys
import os
from datetime import datetime

class BluetoothMessenger:
    def __init__(self):
        self.server_socket = None
        self.client_socket = None
        self.connected = False
        self.running = False
        self.username = "User"
        
    def discover_devices(self):
        """Поиск доступных Bluetooth устройств"""
        print("🔍 Поиск Bluetooth устройств...")
        try:
            devices = bluetooth.discover_devices(duration=8, lookup_names=True, flush_cache=True)
            if not devices:
                print("❌ Устройства не найдены")
                return []
            
            print(f"✅ Найдено {len(devices)} устройств:")
            for i, (addr, name) in enumerate(devices, 1):
                print(f"  {i}. {name} ({addr})")
            
            return devices
        except Exception as e:
            print(f"❌ Ошибка поиска устройств: {e}")
            return []
    
    def start_server(self, port=1):
        """Запуск сервера для входящих соединений"""
        try:
            self.server_socket = bluetooth.BluetoothSocket(bluetooth.RFCOMM)
            self.server_socket.bind(("", port))
            self.server_socket.listen(1)
            
            print(f"🔄 Сервер запущен на порту {port}")
            print("⏳ Ожидание подключения...")
            
            client_socket, address = self.server_socket.accept()
            print(f"✅ Подключение установлено с {address}")
            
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
    
    def connect_to_device(self, address, port=1):
        """Подключение к устройству"""
        try:
            print(f"🔄 Подключение к {address}...")
            
            self.client_socket = bluetooth.BluetoothSocket(bluetooth.RFCOMM)
            self.client_socket.connect((address, port))
            
            print(f"✅ Подключение к {address} установлено")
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
    print("🔵 Bluetooth Мессенджер")
    print("=" * 30)
    
    messenger = BluetoothMessenger()
    
    try:
        while True:
            print("\nВыберите действие:")
            print("1. 🔍 Найти устройства и подключиться")
            print("2. 🔄 Запустить сервер (ожидать подключения)")
            print("3. ❌ Выход")
            
            choice = input("\nВаш выбор (1-3): ").strip()
            
            if choice == '1':
                devices = messenger.discover_devices()
                if not devices:
                    continue
                
                try:
                    device_num = int(input("\nВведите номер устройства для подключения: ")) - 1
                    if 0 <= device_num < len(devices):
                        address = devices[device_num][0]
                        if messenger.connect_to_device(address):
                            messenger.chat_loop()
                    else:
                        print("❌ Неверный номер устройства")
                except ValueError:
                    print("❌ Введите корректный номер")
                except KeyboardInterrupt:
                    print("\n🛑 Операция отменена")
            
            elif choice == '2':
                if messenger.start_server():
                    messenger.chat_loop()
            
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
