from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Book
import xml.etree.ElementTree as ET


def xml_response(root_element, status=200):
    xml_data = ET.tostring(root_element, encoding='utf-8', xml_declaration=True)
    return HttpResponse(xml_data, content_type='application/xml', status=status)


def error_xml(message, status=400):
    root = ET.Element("response")
    status_el = ET.SubElement(root, "status")
    status_el.text = "error"
    message_el = ET.SubElement(root, "message")
    message_el.text = message
    return xml_response(root, status=status)


def success_message_xml(message, status=200):
    root = ET.Element("response")
    status_el = ET.SubElement(root, "status")
    status_el.text = "success"
    message_el = ET.SubElement(root, "message")
    message_el.text = message
    return xml_response(root, status=status)


def parse_xml_body(request):
    try:
        if not request.body:
            return None, "Empty request body"

        print("RAW BODY:", request.body)   # for debugging
        root = ET.fromstring(request.body)
        return root, None
    except ET.ParseError as e:
        return None, f"Invalid XML format: {str(e)}"


def book_to_xml(book):
    book_el = ET.Element("book")
    id_el = ET.SubElement(book_el, "id")
    id_el.text = str(book.id)

    title_el = ET.SubElement(book_el, "title")
    title_el.text = book.title

    author_el = ET.SubElement(book_el, "author")
    author_el.text = book.author

    price_el = ET.SubElement(book_el, "price")
    price_el.text = str(book.price)

    return book_el


@csrf_exempt
def books(request):
    if request.method == "GET":
        all_books = Book.objects.all()
        root = ET.Element("response")
        status_el = ET.SubElement(root, "status")
        status_el.text = "success"

        books_el = ET.SubElement(root, "books")
        for book in all_books:
            books_el.append(book_to_xml(book))

        return xml_response(root, status=200)

    elif request.method == "POST":
        if request.content_type != "application/xml":
            return error_xml("Content-Type must be application/xml", status=415)

        root, error = parse_xml_body(request)
        if error:
            return error_xml(error, status=400)

        title = root.findtext("title")
        author = root.findtext("author")
        price = root.findtext("price")

        if not title or not author or not price:
            return error_xml("title, author, and price are required", status=400)

        try:
            price_value = float(price)
        except ValueError:
            return error_xml("price must be a valid number", status=400)

        book = Book.objects.create(title=title, author=author, price=price_value)

        response_root = ET.Element("response")
        status_el = ET.SubElement(response_root, "status")
        status_el.text = "success"
        message_el = ET.SubElement(response_root, "message")
        message_el.text = "Book created successfully"
        response_root.append(book_to_xml(book))

        return xml_response(response_root, status=201)

    else:
        return error_xml("Method not allowed", status=405)


@csrf_exempt
def book_detail(request, book_id):
    try:
        book = Book.objects.get(id=book_id)
    except Book.DoesNotExist:
        return error_xml("Book not found", status=404)

    if request.method == "GET":
        root = ET.Element("response")
        status_el = ET.SubElement(root, "status")
        status_el.text = "success"
        root.append(book_to_xml(book))
        return xml_response(root, status=200)

    elif request.method == "PUT":
        if request.content_type != "application/xml":
            return error_xml("Content-Type must be application/xml", status=415)

        root, error = parse_xml_body(request)
        if error:
            return error_xml(error, status=400)

        title = root.findtext("title")
        author = root.findtext("author")
        price = root.findtext("price")

        if title is not None:
            book.title = title
        if author is not None:
            book.author = author
        if price is not None:
            try:
                book.price = float(price)
            except ValueError:
                return error_xml("price must be a valid number", status=400)

        book.save()

        response_root = ET.Element("response")
        status_el = ET.SubElement(response_root, "status")
        status_el.text = "success"
        message_el = ET.SubElement(response_root, "message")
        message_el.text = "Book updated successfully"
        response_root.append(book_to_xml(book))

        return xml_response(response_root, status=200)

    elif request.method == "DELETE":
        book.delete()
        return success_message_xml("Book deleted successfully", status=200)

    else:
        return error_xml("Method not allowed", status=405)