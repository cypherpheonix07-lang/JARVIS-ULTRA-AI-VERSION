# -*- coding: UTF-8 -*-
"""
    Ultra-Jarvis: LINKS Mark II Core Client
    Based on Pytron - The MVC Links Interface
"""

import os
import time
import datetime
import xml.etree.ElementTree as ET
import ast
import urllib.request
import urllib.parse
from typing import Optional, List, Union

class LinksClient:
    """ Main J.A.R.V.I.S. LINKS Client (Python 3.10) """
    
    def __init__(self, port: str = '54657', key: str = 'ABC1234', ip: str = '127.0.0.1'):
        self.ip = ip
        self.port = port
        self.key = key
        
        # Path resolution for UserVariables.xml
        try:
            self.appdata = os.getenv('APPDATA')
            if self.appdata:
                self.xml_path = os.path.join(self.appdata, 'LINKS', 'Customization', 'XML')
            else:
                self.xml_path = None
        except Exception:
            self.xml_path = None

    def talk(self, text: str):
        """ Speaks through LINKS """
        try:
            fcn = f'[Speak("{text}")]'
            return self._get_request(fcn)
        except Exception as e:
            print(f"[LinksClient] Talk error: {e}")
            return False

    def emulate_speech(self, command: str):
        """ Sends an Emulate Speech Command """
        try:
            fcn = f'[EmulateSpeech("{command}")]'
            return self._get_request(fcn)
        except Exception as e:
            print(f"[LinksClient] Emulate error: {e}")
            return False

    def custom(self, action_string: str):
        """ Dispatches a raw LINKS Action string """
        return self._get_request(action_string)

    def get_variable(self, var_name: str) -> Optional[str]:
        """ Gets a variable from UserVariables.xml """
        try:
            fcn = f'[Get("{var_name}")]'
            res = self._get_request(fcn)
            # If we have local path access, we can double check the XML
            if self.xml_path:
                return self._get_xml_value(var_name)
            return res
        except Exception:
            return None

    def set_variable(self, var_name: str, var_value: str):
        """ Sets a variable in LINKS """
        try:
            fcn = f'[Set("{var_name}", "{var_value}")]'
            return self._get_request(fcn)
        except Exception:
            return False

    def call_command(self, command: str):
        """ Calls a LINKS command by name """
        try:
            fcn = f'[CallCommand("{command}")]'
            return self._get_request(fcn)
        except Exception:
            return False

    def _get_request(self, fcn: str):
        """ Dispatches the HTTP request to the LINKS Web API """
        try:
            # URL Encoding the function call is critical
            encoded_fcn = urllib.parse.quote(fcn)
            url = f"http://{self.ip}:{self.port}/?action={encoded_fcn}&key={self.key}&output=json"
            
            with urllib.request.urlopen(url, timeout=2) as response:
                if response.status == 200:
                    raw = response.read().decode('utf-8')
                    # Parse the semi-JSON response from LINKS
                    # LINKS often returns multiline text with JSON inside
                    lines = raw.strip().splitlines()
                    for line in lines:
                        if line.startswith('{') and line.endswith('}'):
                            data = ast.literal_eval(line)
                            return data.get('response')
                return None
        except Exception as e:
            # print(f"[LinksClient] Request failed: {e}")
            return None

    def _get_xml_value(self, var_name: str) -> Optional[str]:
        """ Local XML parsing for UserVariables.xml """
        if not self.xml_path: return None
        _path = os.path.join(self.xml_path, 'UserVariables.xml')
        if not os.path.exists(_path): return None
        
        try:
            tree = ET.parse(_path)
            root = tree.getroot()
            for variable in root.findall('Variable'):
                n = variable.find('Name').text
                if n == var_name:
                    v = variable.find('Value')
                    return v.text
            return None
        except Exception:
            return None

if __name__ == "__main__":
    client = LinksClient()
    print("Testing J.A.R.V.I.S. Bridge...")
    client.talk("Bridge test successful. Standing by.")
