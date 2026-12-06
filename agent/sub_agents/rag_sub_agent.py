from agent.load_prompt import sub_agents_config

rag_sub_agent = {
    "name":sub_agents_config["ragflow"]["name"],
    "description":sub_agents_config["ragflow"]["description"],
    "system_prompt":sub_agents_config["ragflow"]["system_prompt"],
    "tools":sub_agents_config["ragflow"]["tools"],
}