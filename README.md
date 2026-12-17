# 🔐 Password Security Checker V2

Python tool that checks password strength, estimates crack time, and checks data breaches.

## Features
- Score 0-100 based on length, capital, number, symbol, common-password check
- Entropy calculation + crack time estimation
- Breach check via Have I Been Pwned API using k-anonymity (only SHA-1 prefix sent)
- Secure password generation using secrets module
- Hidden input using getpass

## How to run
python password_checker.py

## Tech
Python, hashlib, re, getpass, secrets, urllib.request, math

## Made by
Fathima Rahna Aswar - Aspiring SOC Analyst
