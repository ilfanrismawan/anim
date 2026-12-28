using System;using System.Diagnostics;using System.IO;using System.Windows.Forms;
class P{[STAThread]static void Main(){
 string a=AppDomain.CurrentDomain.BaseDirectory, f=Path.Combine(a,@"tools\editor\editor.pyw");
 string d=Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData)+@"\Programs\Python";
 string py="pythonw.exe";
 if(Directory.Exists(d)){string[] v=Directory.GetDirectories(d,"Python3*");Array.Sort(v,(x,y)=>Directory.GetLastWriteTime(y).CompareTo(Directory.GetLastWriteTime(x)));
  foreach(string q in v){string c=Path.Combine(q,"pythonw.exe");if(File.Exists(c)){py=c;break;}}}
 if(!File.Exists(f)){MessageBox.Show("File aplikasi tidak ditemukan:\n"+f+"\n\nSimpan Editor Video.exe di folder D:\\Anim. Untuk Desktop, buat pintasan (shortcut), jangan dipindah.","Editor Video");return;}
 try{Process.Start(new ProcessStartInfo(py,"\""+f+"\""){UseShellExecute=false,WorkingDirectory=a});}
 catch(Exception e){MessageBox.Show("Python tidak bisa dibuka.\n"+e.Message,"Editor Video");}}}
