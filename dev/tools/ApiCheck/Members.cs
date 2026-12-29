using System;using System.IO;using System.Linq;using System.Collections.Generic;using System.Reflection.Metadata;using System.Reflection.PortableExecutable;
var r=new PEReader(File.OpenRead(args[0])).GetMetadataReader();var set=new SortedSet<string>();
string T(TypeReferenceHandle h){var t=r.GetTypeReference(h);return (t.ResolutionScope.Kind==HandleKind.TypeReference?T((TypeReferenceHandle)t.ResolutionScope)+"/":r.GetString(t.Namespace)+".")+r.GetString(t.Name);}
foreach(var h in r.TypeReferences){var n=T(h);if(n.StartsWith("Unity"))set.Add(n+"|");}
foreach(var h in r.MemberReferences){var m=r.GetMemberReference(h);if(m.Parent.Kind==HandleKind.TypeReference){var n=T((TypeReferenceHandle)m.Parent);if(n.StartsWith("Unity"))set.Add(n+"|"+r.GetString(m.Name));}}
foreach(var s in set)Console.WriteLine(s);
