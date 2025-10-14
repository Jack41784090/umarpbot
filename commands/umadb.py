from time import sleep
from typing import Optional
import discord
from discord.ext import commands
import re
pattern = r"(?i)\b(approved|not checked|denied)\b"

class Uma:
    def __init__(self, name: str, thread_id: int):
        self.name = name
        self.thread_id = thread_id
        
    def __eq__(self, other):
        if isinstance(other, Uma):
            return self.thread_id == other.thread_id
        return False

class UmaData(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.sub_channels_dict: dict[int, dict[str, discord.ForumTag]] = {}
        self.db = {}  # todo: replace with actual db connection

    def _get_all_submission_forums(self):
        forums: list[discord.ForumChannel] = []
        for guild in self.bot.guilds:
            for channel in guild.channels:
                if isinstance(channel, discord.ForumChannel):
                    tag_names = []
                    for tag in channel.available_tags:
                        if re.search(pattern, tag.name): tag_names.append(tag.name)
                    # print(tag_names)
                    # if 'Approved' in tag_names:
                    #     print(tag_names)
                    if len(tag_names) == 3:
                        forums.append(channel)
        return forums
    def _setup_forum_tags(self, subchannels: Optional[list[discord.ForumChannel]] = None):
        subchannels = subchannels if subchannels else self._get_all_submission_forums()
        for forum in subchannels:
            # Find the tag IDs for approved, denied, and not checked
            approved_tag = None
            denied_tag = None
            not_checked_tag = None
            
            for tag in forum.available_tags:
                tag_lower = tag.name.lower()
                if re.search(r"\bapproved\b", tag_lower):
                    approved_tag = tag
                elif re.search(r"\bdenied\b", tag_lower):
                    denied_tag = tag
                elif re.search(r"\bnot checked\b", tag_lower):
                    not_checked_tag = tag
            
            # Only add if all three tags were found
            if approved_tag and denied_tag and not_checked_tag:
                self.sub_channels_dict[forum.id] = {
                    'approved': approved_tag,
                    'denied': denied_tag,
                    'not checked': not_checked_tag
                }
                print(f"Added forum: {forum.name} (ID: {forum.id})")
        print(f"Loaded {len(self.sub_channels_dict)} submission channels")
        print(f"Dictionary: {self.sub_channels_dict}")
    async def _add_notchecked_to_notagposts(self, subchannels: list[discord.ForumChannel]):
        for c in subchannels:
            for post in c.threads:
                if len(post.applied_tags) == 0:
                    not_checked_tag = self.sub_channels_dict[c.id]['not-checked']
                    await post.add_tags(not_checked_tag)
    async def _approve_submission(self, thread: discord.Thread):
        print(f"Approved submission: {thread.name}")
        author = thread.owner
        if author is None and thread.owner_id:
            try:
                author = await self.bot.fetch_user(thread.owner_id)
            except discord.NotFound:
                print(f"Could not find user with ID {thread.owner_id}")
                return
        
        if author:
            await self._append_db(author.id, Uma(thread.name, thread.id))
            try:
                dm_channel = author.dm_channel
                if dm_channel is None:
                    dm_channel = await author.create_dm()
                await dm_channel.send(f"Your submission '{thread.name}' has been approved!")

            except Exception as e:
                print(f"Failed to send DM to {author.name}: {e}")
    async def _deny_submission(self, thread: discord.Thread):
        print(f"Denied submission: {thread.name}")
        author = thread.owner
        if author is None and thread.owner_id:
            try:
                author = await self.bot.fetch_user(thread.owner_id)
            except discord.NotFound:
                print(f"Could not find user with ID {thread.owner_id}")
                return
        
        if author:
            await self._remove_db(author.id, Uma(thread.name, thread.id))
            try:
                dm_channel = author.dm_channel
                if dm_channel is None:
                    dm_channel = await author.create_dm()
                await dm_channel.send(f"Your submission '{thread.name}' has been denied!")
            except Exception as e:
                print(f"Failed to send DM to {author.name}: {e}")
    async def _append_db(self, user_id: int, uma: Uma):
        if user_id not in self.db:
            self.db[user_id] = []
        self.db[user_id].append(uma)
        print(f"Appended UMA {uma.name} for user {user_id} to the database.")
    async def _remove_db(self, user_id: int, uma: Uma):
        if user_id in self.db and uma in self.db[user_id]:
            self.db[user_id].remove(uma)
            print(f"Removed UMA {uma.name} for user {user_id} from the database.")

    @commands.Cog.listener()
    async def on_ready(self):
        subchannels = self._get_all_submission_forums()
        self._setup_forum_tags(subchannels)
        await self._add_notchecked_to_notagposts(subchannels)

    @commands.Cog.listener()
    async def on_thread_update(self, before: discord.Thread, after: discord.Thread):
        if not isinstance(after.parent, discord.ForumChannel):
            return
        if before.applied_tags != after.applied_tags:
            print(f"Tags updated in thread: {after.name}")
            aftertags = [match.group(1).lower() for tag in after.applied_tags if (match := re.search(pattern, tag.name))]
            beforetags = [match.group(1).lower() for tag in before.applied_tags if (match := re.search(pattern, tag.name))]
            print(f"{beforetags} -> {aftertags}")

            this_channel_tags: dict[str, discord.ForumTag] | None = self.sub_channels_dict.get(after.parent.id)
            if not this_channel_tags:
                self._setup_forum_tags();
                await self.on_thread_update(before, after);
                return;

            if len(aftertags) > 1:
                await after.remove_tags(*(this_channel_tags[t] for t in beforetags))
                chosen_tag = (set(aftertags) - set(beforetags)).pop()
                if chosen_tag == 'approved':
                    await self._approve_submission(after)
                elif chosen_tag == 'denied':
                    await self._deny_submission(after)
            elif len(aftertags) == 0:
                await after.add_tags(this_channel_tags['not checked'])
                  
    @commands.command(name='test')
    @commands.is_owner()
    async def __test__(self, ctx):
        await self.on_ready()
        await ctx.send("done")
        pass
             
    @discord.app_commands.command(name='me')
    async def me(self, interaction: discord.Interaction):
        await interaction.response.defer()
        sleep(1)
        data: list[Uma] = self.db.get(interaction.user.id, [])
        embed = discord.Embed(
            title="Kimi no aiba ga!"
            # author=
        ).set_author(
            name=interaction.user.name,
            icon_url=interaction.user.avatar.url if interaction.user.avatar is not None else ''
        )
        
        desc = ''
        guild_id = interaction.guild.id if interaction.guild else None
        for uma in data:
            desc += f" ## [{uma.name}](https://discord.com/channels/{guild_id}/{uma.thread_id})\n" if guild_id else f" ## {uma.name}\n"
        embed.description = desc if desc else "You have no approved UMAs."
        await interaction.followup.send(embed=embed)


async def setup(bot):
    await bot.add_cog(UmaData(bot))