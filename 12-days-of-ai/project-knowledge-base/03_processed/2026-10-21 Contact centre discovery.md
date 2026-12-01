# Contact centre discovery, 21 October 2026

Teams captions, 21 October 2026. Converted from 2026-10-21 Contact centre discovery.vtt.

Captions are machine generated and lossy. Speaker labels can be wrong. Timestamps are the start of each speaker turn.

Marcus Oduya (00:00:04): Morning all. Thanks for making time. This is the first of the discovery sessions for Wayfinder, focused on the contact centre side, so fault triage. I'm Marcus, delivery lead at Halyard. Arjun is our lead AI engineer and will be building most of what we talk about today.

Daniel Reyes (00:00:31): Great. I'm Daniel, I run the contact centre. Ruth is one of my senior team leaders and honestly knows the case types better than anyone.

Ruth Kowalczyk (00:00:44): Hi everyone.

Daniel Reyes (00:01:40): So to set the scene, we get about nine thousand contacts a month that are faults or service requests. Billing is separate, that's another team. Of those nine thousand, roughly sixty two percent are phone, twenty four percent come through the web form and fourteen percent are email.

Ruth Kowalczyk (00:04:10): When a contact comes in the agent creates a case in Salesforce, picks a case type, there are forty six of them, and then sets a priority, P1 to P4. Then for anything that needs a crew they go into Maximo and create the work order. Which means typing it all again. Address, description, the lot. It's swivel chair.

Daniel Reyes (00:07:30): And it's error prone. Our QA audit last quarter found eighteen percent of fault cases had the wrong case type or the wrong priority. Most of those don't matter much. The ones that keep me up at night are the P1s that get set as P2.

Ruth Kowalczyk (00:09:55): P1 is a burst main, no water to a critical customer, sewage overflowing into a waterway, or anything that sounds like contamination. Critical customer is hospitals, dialysis and anyone on the life support register.

Ruth Kowalczyk (00:12:40): The life support register is a flag on the account in Salesforce. Agents are meant to check it, but on a busy morning they don't always.

Arjun Mehta (00:15:20): If this worked well, what would it look like from the agent's seat?

Daniel Reyes (00:15:41): The case comes in, the system suggests the type and the priority and drafts the work order, and the agent checks it and clicks approve. But I want to be clear. Nothing goes to the field without a person approving it. Not in this phase anyway.

Daniel Reyes (00:18:05): Speed matters too. For P2 web forms the median from contact to work order is about forty minutes, mostly because the web forms get worked in batches every hour.

Ruth Kowalczyk (00:21:30): The other thing is odour and taste. Those get typed as water quality other half the time, which means nobody looks at them as a cluster. And leaks are a mess. Leak customer side versus leak network side, agents guess, and if it's customer side we shouldn't be sending a crew at all.

Arjun Mehta (00:24:45): What history do we have to learn from?

Daniel Reyes (00:25:02): Three years of cases in Salesforce. Around three hundred thousand, give or take. Lachlan can tell you about the Maximo side.

Ruth Kowalczyk (00:27:10): Fair warning, the free text is messy. Agents use shorthand. NWS is no water supply, BM is burst main, CS is customer side.

Marcus Oduya (00:30:00): Let me play back actions. Daniel to send the case type list and a sample from the QA audit. Arjun to propose a labelled test set.

Ruth Kowalczyk (00:30:22): My team can relabel cases for you. If you give us a spreadsheet we could do six hundred by the sixth of November.

Arjun Mehta (00:30:40): That would be ideal. Six hundred is a good gold set to start.

Daniel Reyes (00:32:20): One thing I'm not sure about. After hours we use an outsourced provider. I don't know if they're in scope.

Marcus Oduya (00:32:41): I'll check the SOW and come back to you. Let's park it as open.
