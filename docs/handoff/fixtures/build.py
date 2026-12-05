"""Build one authored PDF input for software testing; no proposal/export is revised."""
from pathlib import Path
from pypdf import PdfWriter
from pypdf.generic import DictionaryObject,NameObject,DecodedStreamObject


def build():
    output=Path(__file__).with_name('supported-price-columns.pdf')
    writer=PdfWriter();page=writer.add_blank_page(width=612,height=792)
    font=DictionaryObject({NameObject('/Type'):NameObject('/Font'),NameObject('/Subtype'):NameObject('/Type1'),NameObject('/BaseFont'):NameObject('/Helvetica')})
    page[NameObject('/Resources')]=DictionaryObject({NameObject('/Font'):DictionaryObject({NameObject('/F1'):writer._add_object(font)})})
    commands=[]
    def text(x,y,value):
        value=value.replace('\\','\\\\').replace('(','\\(').replace(')','\\)')
        commands.append(f'BT /F1 10 Tf 1 0 0 1 {x} {y} Tm ({value}) Tj ET')
    for y,value in [(750,'FICTIONAL SOFTWARE TEST INPUT'),(730,'Supplier: Fixture Supplier B'),(710,'Quotation: DEMO-83200'),(690,'Currency: AED')]:text(20,y,value)
    for x,value in [(20,'Description'),(300,'Qty'),(390,'Unit Price'),(490,'Extended Price')]:text(x,650,value)
    for y,values in [(625,['Ergonomic task chair EN 1335','200','410.00','82000.00']),(600,['Delivery and installation','1','1200.00','1200.00'])]:
        for x,value in zip([20,300,390,490],values):text(x,y,value)
    for y,value in [(560,'Subtotal AED 83200.00'),(540,'Tax AED 0.00'),(520,'Grand total AED 83200.00 including tax.'),(480,'Delivery within 10 days in the UAE.'),(460,'Payment due on delivery.'),(440,'Valid until 2999-12-31T00:00:00+00:00.'),(420,'Warranty not stated.')]:text(20,y,value)
    stream=DecodedStreamObject();stream.set_data('\n'.join(commands).encode('ascii'));page[NameObject('/Contents')]=writer._add_object(stream)
    page.compress_content_streams()
    writer.add_metadata({'/Title':'Fictional quotation - software input only','/Producer':'Saqr authored development fixture'})
    writer.write(output)
    print(output.name)


if __name__=='__main__':build()
