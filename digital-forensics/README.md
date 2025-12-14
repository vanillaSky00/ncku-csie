## Overall
Digital Forensics Root-Me Challenge assignments
note polished by `gemini-3`.

## 🧠 1. **Challenge: Deleted File**
**Goal:** Find the owner's name from a USB disk image.  <br>[root-me.org: Deleted-file](https://www.root-me.org/en/Challenges/Forensic/Deleted-file)

**🧩 Concept**
* **Deletion ≠ Erasure:** Deleting a file only removes the pointer (MFT/Inode) and marks the space as "free." The actual data remains in **unallocated space** until overwritten.
* **Method:** We must bypass the OS and parse the raw filesystem to find these "orphaned" data chunks.

**🔍 Workflow**
1.  **Identify:** Recognized the file as a raw disk image (`usb.image`) containing a FAT filesystem.
2.  **Analyze:** 
    - Fast Method (strings): Ran strings -n 8 usb.image.
Why: This extracts all printable text sequences >8 chars, ignoring binary garbage. Since the flag is plain text inside the image, it shows up immediately in the output.

    - Opened the image using **FTK Imager** (or `testdisk`/`mount`) to browse the file structure.
3.  **Recover:** Located a deleted file (`anonyme.png`) in the root directory or unallocated space.
4.  **Solve:** Extracted the flag (Owner: `javier_turcot`) from the recovered file.

**💡 Learned**
* **Raw Image Forensics:** How to mount and navigate raw disk images.
* **Data Recovery:** Using tools like **FTK Imager** to restore deleted artifacts.
* **FAT Structure:** Understanding how simple filesystems store (and hide) data.





## 🧠 2. **Challenge: Job interview**
**Goal:** Retrieve the flag from a forensic evidence file that appears locked or unreadable. <br>
[root-me.org: Job-interview](https://www.root-me.org/en/Challenges/Forensic/Job-interview)

**🧩 Concept**
* **The "Shell" (Container Formats):** The file initially showed "no partition" when analyzed. This is because it was wrapped in a forensic container (like **E01**) or archive format. This acts like a "shell"—you cannot see the filesystem inside until you "break" (mount or extract) this outer layer.
* **RDP Forensics:** The core evidence was a **.bmc** file (Bitmap Cache). This is a Windows artifact that stores small distinct images of what the user viewed via Remote Desktop.

**🔍 Workflow**
1.  **Initial Block:** Ran file system checks (`fsstat`/`mmls`) but found no partitions. The data was hidden inside the "shell."
2.  **Break the Shell:** Identified the file format (E01/Archive), then mounted or extracted it to reveal the internal content.
3.  **Extraction:** Found a `.tar` file inside the container. Extracted it to reveal the actual evidence file: a **.bmc** (Bitmap Cache).
4.  **Reconstruction:** Used `bmc-tools` (or a similar Python script) to parse the bitmap cache and reconstruct the visual output. https://github.com/ANSSI-FR/bmc-tools
5.  **Solve:** The reconstructed image displayed the flag.

**💡 Learned**
* **Container Analysis:** Evidence is often wrapped (`E01`, `tar`, `zip`). We must identify the wrapper "shell" before you can analyze the disk/partitions.
* **Visual Artifacts:** How to reconstruct screen activity from **RDP Cache** files (`.bmc`) to see exactly what the suspect saw.
Reference: <br>
https://www.forensicsware.com/blog/e01-file-format/

https://github.com/ANSSI-FR/bmc-tools

## 🧠 3. **Challenge: Command & Control - level 2**
**Goal:** Identify the name of the workstation from a raw memory dump file.
<br>
[root-me.org: Command-Control-level-2](https://www.root-me.org/en/Challenges/Forensic/Command-Control-level-2)

**🧩 Concept**
* **Memory Forensics:** Analyzing a snapshot of RAM (`.dmp`) to find running processes, network connections, or system configurations that aren't on the hard drive.
* **Volatility:** The standard open-source framework for memory analysis.
* **Profiles:** RAM is a messy "soup" of bytes. Volatility needs a "Profile" (e.g., *Win7SP1x86*) to act as a map, telling it where to look for kernel structures.
* **Environment Variables:** System details (like the Computer Name, Path, Username) are stored in the environment variables of system processes (like `csrss.exe` or `services.exe`).



**🔍 Workflow**
1.  **Profile Identification:** Ran `volatility -f ch2.dmp imageinfo`.
    * *Result:* It suggested `Win7SP1x86`.
2.  **Command Selection:** Decided to check environment variables (`envars`) because that is where hostnames are stored.
3.  **Extraction:** Ran `volatility -f ch2.dmp --profile=Win7SP1x86 envars`.
4.  **Solve:** Scrolled through the output to find the variable `COMPUTERNAME`.
    * *Flag:* `WIN-ETSA91RKCFP`

**💡 Learned**
* **Volatility Basics:** How to determine the OS profile (`imageinfo`) and run plugins.
* **System Enumeration:** Knowing that the workstation name is stored in **Environment Variables** (`envars`) rather than just listing processes (`pslist`).

Reference: <br>
https://exp-blog.com/safe/ctf/rootme/forensic/command-control-level-2/


## 🧠 4. **Challenge: Command & Control - level 5**
**Goal:** Recover the plain-text password for the user "John" from the memory dump.
<br>
[root-me.org: Command-Control-level-5](https://www.root-me.org/en/Challenges/Forensic/Command-Control-level-5)

**🧩 Concept**
* **SAM Database:** Windows stores user credentials in the Security Account Manager (SAM) registry hive. This hive is loaded into memory while the system is running.
* **NTLM Hashing:** Windows does not store passwords in plain text; it stores them as **NTLM hashes**. To get the password, we must extract this hash and "crack" it (reverse it).



**🔍 Workflow**
1.  **Dump Hashes:** Ran `volatility -f ch2.dmp --profile=Win7SP1x86 hashdump`.
    * *Why:* This plugin extracts the SAM database from memory and lists all user password hashes.
2.  **Identify User:** Locate the line for the user **John**.
    * *Format:* `User:RID:LM:NTLM:::`
3.  **Extract:** Copied the **NTLM hash** (the 4th field, usually the long alphanumeric string after the colon).
4.  **Solve:** Googled the hash (or used a rainbow table site like CrackStation).
    * *Result:* The search engine revealed the plain-text password associated with that hash.

**💡 Learned**
* **Credential Harvesting:** How to extract sensitive login data (`hashdump`) directly from RAM without needing the hard drive.
* **OSINT Cracking:** Sometimes you don't need a cracking tool (like John the Ripper); common password hashes are often indexed on Google.

Reference: <br>
https://var3d.tistory.com/entry/Root-me-Command-Control-level-5



### 🧠 5. **Challenge: Active Directory - GPO**
**Goal:** Recover the Administrator's password from a network capture (`.pcap`) of a workstation boot sequence.
<br>
[root-me.org: Active-Directory-GPO](https://www.root-me.org/en/Challenges/Forensic/Active-Directory-GPO)

**🧩 Concept**
* **GPO & SMB:** When a workstation joins a domain, it downloads Group Policy Objects (GPOs) from the Domain Controller via the **SMB Protocol**. These policies control settings, including local user passwords.
* **The "cpassword" Vulnerability:** Historically, admins used Group Policy Preferences (GPP) to set admin passwords. These were stored in an XML file (Groups.xml) in the `cpassword` field.
* **The Public Key:** The AES key used to encrypt this field was hardcoded and **published by Microsoft** on MSDN. This means anyone who can read the XML file (which is everyone on the domain) can decrypt it.
* **Patch Status:** This is a legacy vulnerability. Microsoft patched this in 2014 (MS14-025) by removing the feature, as they realized a static, shared key could not be secured.

**🔍 Workflow**
1.  **Analyze Traffic:** Opened the `.pcap` in **Wireshark**.
2.  **Filter:** Applied `smb2` filter.
    * *Why:* We need to find the specific moment the computer downloaded the policy file (Groups.xml) from the server's file share.
3.  **Follow Stream:** Found the transfer of an XML file and followed the stream (Stream 24) to view the file contents.
4.  **Decrypt:**
    * Found the `cpassword="LjFWQM..."` string for the "Administrator" user.
    * Used a script (with the known Microsoft AES key) to decrypt the string.
    * *Result:* Extracted the plain text password.

**💡 Learned**
* **Protocol Behavior:** Group Policies are just files transferred over SMB during boot.
* **Static Key Risks:** Hardcoding encryption keys in software (or OS features) defeats the purpose of encryption if the key becomes public knowledge.

More to know:

#### **1. Why look for SMB2?**
You look for SMB (Server Message Block) because of **how Active Directory works**.
* **The Logic:** When a Windows computer boots up in a domain, it must "pull" the latest settings (Group Policies) from the Domain Controller.
* **The Location:** These settings are stored in files (XML, INF, etc.) inside a specific shared folder on the server called `SYSVOL`.
* **The Protocol:** Windows uses the **SMB protocol** to transfer files between computers. Therefore, to capture the GPO file being downloaded from the server to the client, you filter for `smb2`.

#### **2. Why did Microsoft publish the key?**
They published it for **compatibility**, not realizing the security impact.
* **The Problem:** The password had to be encrypted so it wasn't just "plain text," but every Windows computer in the world needed to be able to decrypt it to apply the password. This meant the key had to be hardcoded into the OS.
* **The Publication:** Microsoft published the key in their official documentation (MSDN) so that third-party software developers could write tools that worked with Windows Group Policy.
* **The Flaw:** They assumed the security relied on "Who can access the file" (File Permissions). But since *every* user in a company needs to read Group Policies to function, *any* user could download the file, use the public key, and decrypt the Administrator password.

#### **3. Has this changed in later versions?**
**Yes, the feature was removed completely.**
* Microsoft did not just change the key (that wouldn't help, as the new key would still need to be on every computer).
* Instead, they released a security patch (**MS14-025**) that **removed the ability** to store passwords in Group Policy Preferences entirely.
* **So:** This vulnerability is specific to older systems (Server 2008/2012) or systems that were never patched. Modern Windows domains won't allow you to set these passwords anymore.


Reference: <br>

https://digitalitskills.com/root-me-active-directory%E2%80%8A-gpo/

https://github.com/MartinIngesen/gpocrack/blob/master/gpocrack.py

https://docs.microsoft.com/en-us/openspecs/windows_protocols/ms-gppref/2c15cbf0-f086-4c74-8b70-1f2fa45dd4be