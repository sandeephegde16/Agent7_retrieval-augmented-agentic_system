---
title: "Prefab - Dynamic UI"
url: ""
brain: "AI"
source_type: "thought"
captured_at: "2026-05-08T12:56:50.312Z"
tags: []
word_count: 674
---
What it does (plain English)       
                                                                                                                                                                                                                                                    
  You type "make me a stock tracker app" → AI builds it → appears in browser → you say "add a watchlist tab" → app updates itself. No coding by you.                                                                                                
                                                                                                                                                                                                                                                    
  The 4-step flow                                                                                                                                                                                                                                   
                                                                                                       
  1. You type a sentence describing an app
  2. LLM returns a spec — a structured menu of tabs and widgets
  3. Python turns spec into a Prefab file (the actual UI)                                                                                                                                                                                           
  4. Prefab serves it in your browser → live app appears
                                                                                                                                                                                                                                                    
  The KEY idea (most important thing)                                                                  
                                                                                                                                                                                                                                                    
  The LLM does NOT write UI code. It just picks from a menu.                                           
                                     
  Think of it like ordering at a restaurant:                                                                                                                                                                                                        
  - LLM = customer picking from menu
  - Widget catalog = the menu                                                                                                                                                                                                                       
  - Your Python = the kitchen that cooks it                                                            
                                           
  Why this matters: LLMs are bad at "write me a working program" but great at "fill out this form." This design plays to their strengths.
                                                                                                                                                                                                                                                    
  You control the menu. More widgets = more power. The LLM doesn't get smarter — your catalog does.                                                                                                                                                 
                                                                                                                                                                                                                                                    
  The widget menu (catalog)                                                                                                                                                                                                                         
                                                                                                       
  Pre-built building blocks the LLM picks from:
  - stat — big number with label      
  - badges — colored labels in a row                                                                                                                                                                                                                
  - checklist — items with checkboxes
  - progress_list — labeled progress bars                                                                                                                                                                                                           
  - ring — completion dial                                                                             
  - pie / bar / line — charts                                                                                                                                                                                                                       
  - sparkline — mini trend line       
  - table — rows and columns                                                                                                                                                                                                                        
  - text — heading with body                                                                                                                                                                                                                        
                                     
  How it stays alive                                                                                                                                                                                                                                
                                                                                                       
  - Subprocess restart: Every spec change restarts the Prefab server (auto-reload was unreliable)                                                                                                                                                   
  - Crash protection: If LLM generates broken code, it rolls back to last working version so the browser never dies on you
  - Brief reconnect: You see a quick "reconnecting..." flash between updates                                                                                                                                                                        
                                                                                                                                                                                                                                                    
  What you'd type to try it                                                                                                                                                                                                                         
                                                                                                                                                                                                                                                    
  - "Stock tracker with P&L tab" → new app                                                                                                                                                                                                          
  - "Add a watchlist tab" → edits existing app                                                         
  - "Swap pie chart for bar chart" → widget replaced in place                                                                                                                                                                                       
  - "Actually make a CRM dashboard" → full rebuild                                                                                                                                                                                                  
  - "Pomodoro timer for 15 minutes" → tiny one-tab app                                                                                                                                                                                              
                                                                                                                                                                                                                                                    
  Edits work because the planner sees the previous spec and returns a modified one.                                                                                                                                                                 
                                                                                                                                                                                                                                                    
  What it CAN'T do yet                                                                                                                                                                                                                              
                                                                                                       
  1. No memory — tick a checkbox, restart, it's gone. State lives in browser only.                                                                                                                                                                  
  2. You still type in the terminal, not in the browser itself
                                                                                                                                                                                                                                                    
  Fix = wrap as an MCP app with server-side callbacks + SQLite to save state. Then users could type prompts and tick boxes inside the app, and nothing would be lost on refresh.                                                                    
                                     
  Why this is a big deal                                                                                                                                                                                                                            
                                                                                                       
  Building a small internal tool used to cost a frontend dev plus an afternoon. Now it costs one sentence and one LLM call. Loads of "not worth building" ideas suddenly become worth building. That's the real shift — a massive widening of what's
   cheap enough to make.              
                                                                                                                                                                                                                                                    
  Mental model cheat sheet                                                                             
                                     
  ┌──────────────────────┬────────────────────────────────────┐
  │        Piece         │                Role                │
  ├──────────────────────┼────────────────────────────────────┤
  │ LLM                  │ Picks widgets, fills in data       │
  ├──────────────────────┼────────────────────────────────────┤
  │ Widget catalog       │ Menu of available pieces           │                                                                                                                                                                                     
  ├──────────────────────┼────────────────────────────────────┤
  │ Template (dashboard) │ Overall layout shape               │                                                                                                                                                                                     
  ├──────────────────────┼────────────────────────────────────┤                                        
  │ Generator            │ Turns spec into Python file        │
  ├──────────────────────┼────────────────────────────────────┤                                                                                                                                                                                     
  │ Prefab subprocess    │ Renders Python into browser UI     │
  ├──────────────────────┼────────────────────────────────────┤                                                                                                                                                                                     
  │ Rollback             │ Safety net if LLM breaks something │                                        
  └──────────────────────┴────────────────────────────────────┘                                                                                                                                                                                     
                                      
  Things you could extend                                                                                                                                                                                                                           
                                                                                                       
  1. Add a new widget (e.g. radar chart, calendar heatmap) — touch the widget renderer + add it to the LLM's menu                                                                                                                                   
  2. Add a new template (e.g. wizard with next/back) — dashboards aren't the only shape
  3. Feed it real data — replace LLM's made-up sample data with your DB, CSV, or API                                                                                                                                                                
                                                                                                                                                                                                                                                    
  Self-check answers                                                                                                                                                                                                                                
                                                                                                                                                                                                                                                    
  1. Where does spec become Prefab code? Inside the widget rendering function — one block per widget kind                                                                                                                                           
  2. If LLM breaks the file? Script prints the log tail and reverts to last working app
  3. Adding a radar chart? Two places: add a render block for it, then add it to the planner prompt's menu so LLM knows to pick it