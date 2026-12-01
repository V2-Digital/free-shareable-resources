# Triage prototype playback, 17 November 2026

Teams captions, 17 November 2026. Converted from 2026-11-17 Triage prototype playback.vtt.

Captions are machine generated and lossy. Speaker labels can be wrong. Timestamps are the start of each speaker turn.

Marcus Oduya (00:00:08): Okay, we've got Daniel, Ruth and Nina. Margaret is joining a bit later. Arjun, over to you.

Arjun Mehta (00:01:10): So this is a test case coming in from the web form. Watch the side panel in Salesforce. In about twenty seconds you get a suggested case type, a priority and a draft work order. The agent can edit any field, then approve, and only then does the draft go to Maximo.

Ruth Kowalczyk (00:06:30): I like the draft, it's much cleaner than what we type. But I want to see why it thinks it's a P2. Agents won't trust a number with no reason.

Nina Park (00:06:55): We can show a one line reason and the phrases it picked up on. I'll mock that up this week.

Daniel Reyes (00:09:45): Here's a rule I want. If there's any P1 signal, the life support flag, or words like burst or sewage in the creek, it has to suggest P1. The model doesn't get to talk itself down from that.

Arjun Mehta (00:10:12): Agreed. We'll put a deterministic rule layer on top of the model. Rules can raise the priority, the model can never lower it below what the rules say.

Ruth Kowalczyk (00:13:20): Also, forty six case types is too many for this. The top twelve fault types cover something like ninety one percent of the volume.

Daniel Reyes (00:13:48): Let's do that. Model suggests one of the twelve, or other and the agent picks.

Margaret Oyelaran (00:17:00): Sorry I'm late. When do we see actual numbers on accuracy?

Arjun Mehta (00:17:20): The evaluation review is next Tuesday, the twenty fourth. We'll have results on Ruth's gold set.

Margaret Oyelaran (00:19:40): Good. The board keeps asking me about phone calls. I know voice isn't in this phase. I want a view on voice for phase two by the end of January.

Marcus Oduya (00:20:30): So to summarise. Prototype accepted with changes. Show the reason, rule layer for P1, restrict to twelve types plus other.

Daniel Reyes (00:20:51): Yep, happy with that.
